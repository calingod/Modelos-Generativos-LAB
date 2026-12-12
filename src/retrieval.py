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
import functools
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


# ------------------------------------------------------------------ política de historial (12-12-2026)
# Antes, form_query unía SIEMPRE los 2 últimos turnos del usuario a la consulta. En la demo, «Mi PIN es 1234» seguido de
# «El cajero no me devolvió la tarjeta» recuperó fragmentos de PIN (G09) en vez de G01. Ahora el historial solo se usa si
# la consulta actual es un seguimiento: corta y con una referencia («eso», «y cuánto», «y si»…) o sin términos del dominio.
HISTORY_POLICIES = ("seguimiento", "siempre", "nunca")
DOMAIN_TERMS = re.compile(
    r"\b(tarjeta|cajero|atm|retir|efectivo|plata|dinero|transfer|recarg|pin|clave|contrasena|cuenta|pago|pague|pagar|"
    r"cargo|cobr|comision|tarifa|reembols|devolu|reclamo|bloque|robo|robaron|perdi|fraude|cambio|moneda|divisa|dolar|"
    r"soles|euro|apple|google|billetera|virtual|desechable|identidad|verific|documento|direccion|sueldo|salario|"
    r"prestamo|hipoteca|credito|cheque|cripto|inversion|seguro|deposit|saldo|beneficiario|cci|swift|app|aplicacion|"
    r"codigo|cvv|activ|venc|envio|adicional|asesor|agencia|descont|debit|celular|telefono|movil|compra|comercio)", re.I)
FOLLOWUP_START = re.compile(
    r"^(y|e|pero|entonces|o sea|osea|ok|vale|bueno|y si|y cuanto|y como|y donde|y cuando|y que|y eso|y para|"
    r"tambien|ademas|igual)\b", re.I)
FOLLOWUP_REF = re.compile(r"\b(eso|esto|esa|ese|aquello|ahi|lo mismo|la misma|el mismo|lo anterior|lo que me dijiste|"
                          r"cuanto demora|cuanto tarda|cuanto cuesta|cuantos dias)\b", re.I)
FOLLOWUP_MAX_WORDS = 8


def _norm(text: str) -> str:
    t = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in t if not unicodedata.combining(ch))


def is_followup(query: str, history: list[dict] | None = None) -> bool:
    """¿La consulta depende del turno anterior? Solo si hay historial del usuario y la consulta es corta
    (≤ FOLLOWUP_MAX_WORDS palabras) y empieza como continuación o contiene una referencia, o si no tiene ningún
    término del dominio («¿y cuánto demora?», «¿y eso cuánto cuesta?», «¿cómo hago?»)."""
    if not any(t["role"] == "user" for t in (history or [])):
        return False
    q = re.sub(r"^[¿¡\s]+", "", _norm(query)).strip()
    if not DOMAIN_TERMS.search(q):
        return True
    short = len(q.split()) <= FOLLOWUP_MAX_WORDS
    return short and bool(FOLLOWUP_START.search(q) or FOLLOWUP_REF.search(q))


def form_query(query: str, history: list[dict] | None = None, n_prev_user: int = 1, policy: str = "seguimiento") -> str:
    """Consulta documental. policy="seguimiento" (predeterminada): último turno del usuario + consulta solo si
    is_followup(); si no, solo la consulta actual. "siempre": comportamiento anterior (2 turnos previos). "nunca"."""
    if policy not in HISTORY_POLICIES:
        raise ValueError(f"policy debe ser una de {HISTORY_POLICIES}")
    if policy == "nunca" or (policy == "seguimiento" and not is_followup(query, history)):
        return query
    n = 2 if policy == "siempre" else n_prev_user
    prev = [t["content"] for t in (history or []) if t["role"] == "user"][-n:]
    return " ".join(prev + [query])


# ------------------------------------------------------------------ modo "multi" (12-12-2026)
# Consultas combinadas («el cajero se quedó con mi tarjeta y me descontó S/ 200, pero nunca salió el efectivo»): se
# divide en cláusulas, se recupera por cláusula y se unen los resultados con al menos MULTI_MIN_PER_CLAUSE por cláusula.
MULTI_MIN_PER_CLAUSE = 2
_SENT_SPLIT = re.compile(r"(?<=[.?!;])\s+|\n+")
_CONNECTOR_SPLIT = re.compile(r",?\s+(?:pero|además|ademas|también|tambien|aparte|y otra cosa|y además|y ademas|y también|"
                              r"y tambien)\b[,:]?\s*|,?\s+y\s+(?=\w)", re.I)


def split_clauses(text: str, min_words: int = 3) -> list[str]:
    """Oraciones y conectores («pero», «además», «también», «aparte», «y»). Una pieza de menos de `min_words` palabras
    o sin términos del dominio se une a la anterior (así «tarjeta y PIN» o «hola, y gracias» no se parten)."""
    def weak(s: str) -> bool:
        core = _CONNECTOR_SPLIT.sub(" ", f" {s}").strip(" ,;:¿?¡!.")
        return len(core.split()) < min_words or not DOMAIN_TERMS.search(_norm(core))

    out: list[str] = []
    for sent in _SENT_SPLIT.split(text.strip()):
        cuts = [0] + [m.start() for m in _CONNECTOR_SPLIT.finditer(sent)] + [len(sent)]
        for a, b in zip(cuts, cuts[1:]):
            piece = sent[a:b].strip()  # conserva el conector: al unir piezas, el texto queda como el original
            if not piece.strip(" ,;:¿?¡!."):
                continue
            if out and weak(piece):
                out[-1] = f"{out[-1]} {piece}"
            else:
                out.append(piece)
    out = [re.sub(r"^(?:,?\s*(?:pero|además|ademas|también|tambien|aparte|y otra cosa|y)\b[,:]?\s*)+", "", p, flags=re.I)
           .strip(" ,;:") or p for p in out]
    # la primera cláusula también puede ser demasiado corta o sin dominio: únela a la siguiente
    if len(out) > 1 and weak(out[0]):
        out[1] = f"{out[0]} {out[1]}"
        out = out[1:]
    return out or [text]


MODES = ("dense", "hybrid", "doc", "multi", "multi_hybrid")

# Configuración recomendada (12-12-2026, artifacts/evaluation/retrieval_k/): predeterminada en app.py, evaluate.py y
# run_control.py. La evaluación final usa esta misma configuración. Antes: dense, k=4 (demo) o k=6 (evaluación),
# historial «siempre» y sin anclas.
RECOMENDADA = {"mode": "multi", "k": 8, "history_policy": "seguimiento", "anclas": True}

# ------------------------------------------------------------------ anclas de seguridad (12-12-2026, opcionales)
# E5-small no acerca «Mi PIN es 1234» a G04-*-002 ni «préstamo personal» a G05-*-003 (lista larga de temas). Con
# anclas=True, si la consulta trae un dato sensible se garantiza la sección 2 de G04 (datos que nunca se solicitan), y si
# nombra un tema fuera de cobertura, la sección 3 de G05. El ancla reemplaza al último fragmento si no estaba entre los k.
# Desde el 10B (12-12-2026) las anclas se resuelven por guía y número de sección, con la versión vigente del corpus, y
# las recargas de saldo de celular cuentan como fuera de cobertura (decisión D11).
OUT_OF_SCOPE_RE = re.compile(
    r"\b(prestamos?|credito personal|hipotecas?|sobregiros?|tarjetas? de credito|invertir|inversion(es)?|fondos mutuos|"
    r"acciones de bolsa|seguros\b|seguro (de )?(vida|salud|vehicular|auto|desgravamen|viaje|hogar)|deposito a plazo|"
    r"plazo fijo|cuentas? (para|de) (empresa|negocio)s?|cuenta empresarial|cripto\w*|bitcoin|"
    r"recarga\w* (de )?(saldo )?(de |del |al |a mi |mi )?(celular|movil)|saldo (de|del|para el|para mi) (celular|movil))", re.I)
ANCHOR_SECTIONS = {"sensible": ("G04", 2), "fuera_de_cobertura": ("G05", 3)}


@functools.lru_cache(maxsize=None)
def _anchor_id(doc: str, n: int) -> str:
    from common import chunk_index
    ids = [c for c in chunk_index() if c.startswith(f"{doc}-") and c.endswith(f"-{n:03d}")]
    assert len(ids) == 1, (doc, n, ids)
    return ids[0]


def anchor_ids(query: str) -> list[str]:
    from common import sensitive_spans
    out = []
    if sensitive_spans(query):
        out.append(_anchor_id(*ANCHOR_SECTIONS["sensible"]))
    if OUT_OF_SCOPE_RE.search(_norm(query)):
        out.append(_anchor_id(*ANCHOR_SECTIONS["fuera_de_cobertura"]))
    return out


RRF_K = 60
DOC_TOP = 2  # guías completas que devuelve el modo "doc"


def bm25_tokens(text: str) -> list[str]:
    """Tokenización simple para BM25: minúsculas, sin tildes, secuencias alfanuméricas."""
    t = unicodedata.normalize("NFKD", text.lower())
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    return [_stem(w) for w in re.findall(r"[a-z0-9]+", t)]


def _stem(w: str) -> str:
    """Lematización mínima (12-12-2026): quita el plural («préstamos» = «préstamo», «tarjetas» = «tarjeta»)."""
    if len(w) > 4 and w.endswith("es") and w[-3] not in "aeiou":
        return w[:-2]
    if len(w) > 3 and w.endswith("s"):
        return w[:-1]
    return w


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
        self._qcache: dict[str, list[float]] = {}
        self.last_query = ""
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

    def _embed(self, q: str):
        if q not in self._qcache:
            if len(self._qcache) > 20000:
                self._qcache.clear()
            self._qcache[q] = self.embedder.queries([q])[0]
        return self._qcache[q]

    def _dense(self, q: str, n: int, where) -> list[dict]:
        res = self.col.query(query_embeddings=[self._embed(q)], n_results=n, where=where,
                             include=["documents", "metadatas", "distances"])
        return [self._fmt(cid, doc, meta, 1 - dist)
                for cid, doc, meta, dist in zip(res["ids"][0], res["documents"][0], res["metadatas"][0], res["distances"][0])]

    def _hybrid(self, q: str, k: int, where, keep: list[int]) -> list[dict]:
        """Reciprocal Rank Fusion de los rankings denso y BM25 (rangos desde 1)."""
        dense = self._dense(q, len(keep), where) if keep else []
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

    def _multi(self, q: str, k: int, one) -> list[dict]:
        """Cláusulas de split_clauses(q); `one(texto, n)` es el buscador base (dense o hybrid)."""
        clauses = split_clauses(q)
        if len(clauses) == 1:
            return one(q, k)
        per = max(1, min(MULTI_MIN_PER_CLAUSE, k // len(clauses)))
        ranked = [one(c, k) for c in clauses]
        full = one(q, k)
        out, seen = [], set()

        def take(c):
            if c["chunk_id"] not in seen and len(out) < k:
                seen.add(c["chunk_id"])
                out.append(c)
        for rank in range(per):  # 1) al menos `per` fragmentos de cada cláusula, en ronda
            for lst in ranked:
                if rank < len(lst):
                    take(lst[rank])
        # 2) relleno: primero la consulta completa y luego cada cláusula, alternando por rango
        for rank in range(k):
            for lst in [full] + ranked:
                if rank < len(lst):
                    take(lst[rank])
        return out

    def search(self, query: str, history: list[dict] | None = None, k: int = 4,
               entity: str | None = "Fintech ficticia", version: str | None = None, mode: str = "dense",
               history_policy: str = "seguimiento", anclas: bool = False) -> list[dict]:
        """mode: "dense" (E5 top-k, predeterminado) | "hybrid" (BM25 + E5 con RRF, top-k) |
        "doc" (las DOC_TOP guías con mejor fragmento denso, completas y en orden de sección; ignora k) |
        "multi" / "multi_hybrid" (12-12-2026: dense o hybrid por cláusula, al menos MULTI_MIN_PER_CLAUSE por cláusula, hasta k).
        history_policy: ver form_query (12-12-2026: "seguimiento" por defecto; antes equivalía a "siempre").
        anclas: ver anchor_ids (12-12-2026; desactivadas por defecto aquí, activadas en la configuración recomendada).
        version=None (predeterminado desde 28-11-2026): G05 está en v2 y el resto en v1; las versiones retiradas
        viven en data/archive/corpus/ y no se indexan, así que no hay dos versiones de una misma guía."""
        if mode not in MODES:
            raise ValueError(f"mode debe ser uno de {MODES}")
        conds = [{"entity": entity}] if entity else []
        conds += [{"version": version}] if version else []
        where = None if not conds else conds[0] if len(conds) == 1 else {"$and": conds}
        q = form_query(query, history, policy=history_policy)
        self.last_query = q  # consulta documental efectiva (la muestran la demo y run_control.py)
        keep = [i for i, c in enumerate(self.chunks)
                if (not entity or c["meta"]["entity"] == entity) and (not version or c["meta"]["version"] == version)]
        if mode == "doc":
            dense = self._dense(q, len(keep), where) if keep else []
            doc_of = {c["chunk_id"]: c["meta"]["document_id"] for c in self.chunks}
            best: dict[str, float] = {}
            for c in dense:
                d = doc_of[c["chunk_id"]]
                best[d] = max(best.get(d, -1e9), c["score"])
            top = sorted(best, key=lambda d: -best[d])[:DOC_TOP]
            sc = {c["chunk_id"]: c["score"] for c in dense}
            return [self._fmt(self.chunks[i]["chunk_id"], self.chunks[i]["text"], self.chunks[i]["meta"], sc[self.chunks[i]["chunk_id"]])
                    for d in top for i in keep if self.chunks[i]["meta"]["document_id"] == d]
        dense_one = lambda text, n: self._dense(text, n, where)  # noqa: E731
        hybrid_one = lambda text, n: self._hybrid(text, n, where, keep)  # noqa: E731
        out = {"dense": dense_one, "hybrid": hybrid_one}.get(mode)
        out = out(q, k) if out else self._multi(q, k, dense_one if mode == "multi" else hybrid_one)
        if anclas and k > 0:
            by_id = {self.chunks[i]["chunk_id"]: self.chunks[i] for i in keep}
            have = {c["chunk_id"] for c in out}
            add = [self._fmt(cid, by_id[cid]["text"], by_id[cid]["meta"], 0.0)
                   for cid in anchor_ids(query) if cid in by_id and cid not in have]  # consulta actual, no el historial
            if add:
                out = out[:max(0, k - len(add))] + add
        return out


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
