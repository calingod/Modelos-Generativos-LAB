"""Recuperación de evidencia: multilingual-e5-small + Chroma.

  python src/retrieval.py build                      # indexa data/corpus en artifacts/chroma
  python src/retrieval.py query "se tragó mi tarjeta"
  python src/retrieval.py eval --split validation    # recall@k contra gold_chunk_ids

E5 exige prefijos: "query: " para consultas y "passage: " para fragmentos.
El embedder "hash" existe solo para pruebas sin internet (no tiene calidad semántica).
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_corpus_chunks, read_jsonl  # noqa: E402

E5_ID = "intfloat/multilingual-e5-small"
DEFAULT_DIR = ROOT / "artifacts" / "chroma"
COLLECTION = "intentaug_corpus"
META_KEYS = ["document_id", "title", "section", "entity", "topic", "version", "source", "approved_on", "reviewer", "file"]


class E5Embedder:
    name = E5_ID

    def __init__(self, model_id: str = E5_ID, revision: str | None = None, device: str | None = None):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_id, revision=revision, device=device)
        self.tokenizer = self.model.tokenizer
        self.revision = revision

    def count_tokens(self, text: str) -> int:
        return len(self.tokenizer(text, add_special_tokens=False)["input_ids"])

    def passages(self, texts):
        return self.model.encode([f"passage: {t}" for t in texts], normalize_embeddings=True).tolist()

    def queries(self, texts):
        return self.model.encode([f"query: {t}" for t in texts], normalize_embeddings=True).tolist()


class HashEmbedder:
    """Solo pruebas offline: n-gramas de caracteres con hashing."""
    name = "hash-ngrams-test"
    revision = None

    def __init__(self, dim: int = 384):
        self.dim = dim

    def count_tokens(self, text):
        return len(text.split())

    def _emb(self, t):
        v = np.zeros(self.dim)
        t = f" {t.lower()} "
        for n in (3, 4):
            for i in range(len(t) - n + 1):
                v[int(hashlib.md5(t[i:i + n].encode()).hexdigest(), 16) % self.dim] += 1
        return (v / (np.linalg.norm(v) or 1)).tolist()

    def passages(self, texts):
        return [self._emb(t) for t in texts]

    queries = passages


def get_embedder(kind: str = "e5", revision: str | None = None):
    return HashEmbedder() if kind == "hash" else E5Embedder(revision=revision)


def _client(persist_dir: Path):
    import chromadb
    return chromadb.PersistentClient(path=str(persist_dir))


def build_index(persist_dir: Path = DEFAULT_DIR, embedder=None, max_tokens: int = 300, overlap: int = 50) -> int:
    embedder = embedder or get_embedder()
    chunks = load_corpus_chunks(max_tokens=max_tokens, overlap=overlap, count_tokens=embedder.count_tokens)
    client = _client(persist_dir)
    try:
        client.delete_collection(COLLECTION)
    except Exception:  # noqa: BLE001
        pass
    col = client.create_collection(COLLECTION, configuration={"hnsw": {"space": "cosine"}}, embedding_function=None,
                                   metadata={"embedder": embedder.name, "embedder_revision": str(embedder.revision)})
    col.add(ids=[c["chunk_id"] for c in chunks], documents=[c["text"] for c in chunks],
            embeddings=embedder.passages([f"{c['title']}. {c['section']}. {c['text']}" for c in chunks]),
            metadatas=[{k: c[k] for k in META_KEYS} for c in chunks])
    (persist_dir / "index_info.json").write_text(json.dumps({
        "embedder": embedder.name, "embedder_revision": embedder.revision, "n_chunks": len(chunks),
        "max_tokens": max_tokens, "overlap": overlap, "chunk_ids": [c["chunk_id"] for c in chunks]}, indent=2), encoding="utf-8")
    return len(chunks)


def form_query(query: str, history: list[dict] | None = None, n_prev_user: int = 2) -> str:
    """Consulta documental = turnos previos del usuario relevantes + pregunta actual."""
    prev = [t["content"] for t in (history or []) if t["role"] == "user"][-n_prev_user:]
    return " ".join(prev + [query])


MODES = ("dense", "hybrid", "doc")
RRF_K = 60
DOC_TOP = 2  # guías completas que devuelve el modo "doc"


def bm25_tokens(text: str) -> list[str]:
    """Tokenización simple para BM25: minúsculas, sin tildes, secuencias alfanuméricas."""
    t = unicodedata.normalize("NFKD", text.lower())
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    return re.findall(r"[a-z0-9]+", t)


class BM25:
    """BM25 Okapi en Python puro (k1=1.5, b=0.75)."""

    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tf = [collections.Counter(d) for d in docs]
        self.len = [len(d) for d in docs]
        self.avgdl = (sum(self.len) / len(docs)) if docs else 0.0
        df = collections.Counter(t for d in docs for t in set(d))
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def scores(self, query: list[str]) -> list[float]:
        out = []
        for tf, dl in zip(self.tf, self.len):
            s = 0.0
            for t in query:
                f = tf.get(t, 0)
                if f:
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / (self.avgdl or 1)))
            out.append(s)
        return out


class Retriever:
    def __init__(self, persist_dir: Path = DEFAULT_DIR, embedder=None, kind: str = "e5"):
        info_path = Path(persist_dir) / "index_info.json"
        if not info_path.exists():
            raise SystemExit(f"No hay índice en {persist_dir}. Ejecute: python src/retrieval.py build")
        info = json.loads(info_path.read_text(encoding="utf-8"))
        if embedder is None:
            kind = "hash" if info["embedder"].startswith("hash") else kind
            embedder = get_embedder(kind, info.get("embedder_revision") if info.get("embedder_revision") != "None" else None)
        self.embedder = embedder
        self.col = _client(Path(persist_dir)).get_collection(COLLECTION)
        # Copia en memoria del corpus indexado: la usan BM25 y el modo "doc".
        allc = self.col.get(include=["documents", "metadatas"])
        order = sorted(range(len(allc["ids"])), key=lambda i: allc["ids"][i])  # G01-v1-001 < G01-v1-002 < ... = orden de sección
        self.chunks = [{"chunk_id": allc["ids"][i], "text": allc["documents"][i], "meta": allc["metadatas"][i]} for i in order]
        self.bm25 = BM25([bm25_tokens(f"{c['meta']['title']}. {c['meta']['section']}. {c['text']}") for c in self.chunks])

    @staticmethod
    def _fmt(cid: str, doc: str, meta: dict, score: float) -> dict:
        return {"chunk_id": cid, "entity": meta["entity"], "title": meta["title"], "section": meta["section"],
                "text": doc, "score": round(score, 4)}

    def _dense(self, q: str, n: int, where) -> list[dict]:
        res = self.col.query(query_embeddings=self.embedder.queries([q]), n_results=n, where=where,
                             include=["documents", "metadatas", "distances"])
        return [self._fmt(cid, doc, meta, 1 - dist)
                for cid, doc, meta, dist in zip(res["ids"][0], res["documents"][0], res["metadatas"][0], res["distances"][0])]

    def search(self, query: str, history: list[dict] | None = None, k: int = 4,
               entity: str | None = "Fintech ficticia", version: str | None = None, mode: str = "dense") -> list[dict]:
        """mode: "dense" (E5 top-k, predeterminado) | "hybrid" (BM25 + E5 con RRF, top-k) |
        "doc" (las DOC_TOP guías con mejor fragmento denso, completas y en orden de sección; ignora k).
        version=None (predeterminado desde 28-11-2026): G05 está en v2 y el resto en v1; las versiones retiradas
        viven en data/archive/corpus/ y no se indexan, así que no hay dos versiones de una misma guía."""
        if mode not in MODES:
            raise ValueError(f"mode debe ser uno de {MODES}")
        conds = [{"entity": entity}] if entity else []
        conds += [{"version": version}] if version else []
        where = None if not conds else conds[0] if len(conds) == 1 else {"$and": conds}
        q = form_query(query, history)
        if mode == "dense":
            return self._dense(q, k, where)

        keep = [i for i, c in enumerate(self.chunks)
                if (not entity or c["meta"]["entity"] == entity) and (not version or c["meta"]["version"] == version)]
        dense = self._dense(q, len(keep), where) if keep else []
        if mode == "doc":
            doc_of = {c["chunk_id"]: c["meta"]["document_id"] for c in self.chunks}
            best: dict[str, float] = {}
            for c in dense:
                d = doc_of[c["chunk_id"]]
                best[d] = max(best.get(d, -1e9), c["score"])
            top = sorted(best, key=lambda d: -best[d])[:DOC_TOP]
            sc = {c["chunk_id"]: c["score"] for c in dense}
            return [self._fmt(self.chunks[i]["chunk_id"], self.chunks[i]["text"], self.chunks[i]["meta"], sc[self.chunks[i]["chunk_id"]])
                    for d in top for i in keep if self.chunks[i]["meta"]["document_id"] == d]

        # hybrid: Reciprocal Rank Fusion de los rankings denso y BM25 (rangos desde 1)
        bm = self.bm25.scores(bm25_tokens(q))
        bm_rank = sorted(keep, key=lambda i: (-bm[i], i))
        rrf = collections.defaultdict(float)
        for r, c in enumerate(dense, 1):
            rrf[c["chunk_id"]] += 1 / (RRF_K + r)
        for r, i in enumerate(bm_rank, 1):
            rrf[self.chunks[i]["chunk_id"]] += 1 / (RRF_K + r)
        by_id = {self.chunks[i]["chunk_id"]: self.chunks[i] for i in keep}
        top = sorted(rrf, key=lambda cid: (-rrf[cid], cid))[:k]
        return [self._fmt(cid, by_id[cid]["text"], by_id[cid]["meta"], rrf[cid]) for cid in top]


def eval_retrieval(retriever: Retriever, records: list[dict], k: int, mode: str = "dense") -> dict:
    rows = []
    for r in records:
        gold = set(r.get("gold_chunk_ids") or [])
        got = [c["chunk_id"] for c in retriever.search(r["query"], r.get("history"), k=k, mode=mode)]
        rows.append({"id": r["id"], "recall": len(gold & set(got)) / len(gold) if gold else None, "gold": sorted(gold), "got": got})
    vals = [x["recall"] for x in rows if x["recall"] is not None]
    return {"mode": mode, "k": k if mode != "doc" else None, "n": len(vals),
            "recall_at_k": round(sum(vals) / len(vals), 4) if vals else None,
            "full_recall_rate": round(sum(v == 1 for v in vals) / len(vals), 4) if vals else None,
            "mean_chunks": round(sum(len(x["got"]) for x in rows) / len(rows), 2) if rows else None, "rows": rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "query", "eval"])
    ap.add_argument("text", nargs="?")
    ap.add_argument("--dir", default=str(DEFAULT_DIR))
    ap.add_argument("--embedder", default="e5", choices=["e5", "hash"])
    ap.add_argument("--revision", default=None, help="revisión fija de E5 (recomendado registrarla)")
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--split", default="validation")
    ap.add_argument("--mode", default="dense", choices=MODES,
                    help="dense: E5 top-k | hybrid: BM25+E5 con RRF top-k | doc: 2 guías completas (ignora k)")
    a = ap.parse_args()
    d = Path(a.dir)
    if a.cmd == "build":
        n = build_index(d, get_embedder(a.embedder, a.revision))
        print(f"{n} fragmentos indexados en {d}")
    elif a.cmd == "query":
        for c in Retriever(d).search(a.text, k=a.k, mode=a.mode):
            print(f"{c['score']:.3f} [{c['chunk_id']}] {c['title']} / {c['section']}: {c['text'][:90]}...")
    else:
        res = eval_retrieval(Retriever(d), read_jsonl(ROOT / "data" / "processed" / f"{a.split}.jsonl"), a.k, a.mode)
        tag = f"k{a.k}" if a.mode == "dense" else "doc" if a.mode == "doc" else f"hybrid_k{a.k}"
        out = ROOT / "artifacts" / "evaluation" / f"retrieval_{a.split}_{tag}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        lab = "doc" if a.mode == "doc" else f"{a.mode} k={a.k}"
        print(f"[{lab}] recall = {res['recall_at_k']} | recuperación completa = {res['full_recall_rate']} "
              f"| fragmentos medios = {res['mean_chunks']} (n={res['n']}) -> {out}")


if __name__ == "__main__":
    main()
