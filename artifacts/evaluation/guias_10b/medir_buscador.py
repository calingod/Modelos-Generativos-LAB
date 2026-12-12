"""Buscador antes/después de la revisión de guías (10B, 12-12-2026): 760 frases de BANKING77-es y casos de control.

  python artifacts/evaluation/guias_10b/medir_buscador.py --etiqueta antes     # corpus e índice previos
  python artifacts/evaluation/guias_10b/medir_buscador.py --etiqueta despues   # corpus nuevo, índice reconstruido

El oro de las 760 frases sale de data/ontology/intents_map.csv y el de control de data/control/casos_demo.jsonl, cada uno
con los chunk_id de su versión del corpus. No usa data/processed/test.jsonl.
"""
import argparse
import collections
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from common import read_jsonl  # noqa: E402
from retrieval import Retriever  # noqa: E402

OUT = Path(__file__).resolve().parent
CONFIGS = [("dense", 6, False, "nunca"), ("multi", 8, True, "seguimiento")]

ap = argparse.ArgumentParser()
ap.add_argument("--etiqueta", required=True)
a = ap.parse_args()

imap = {r["intent"]: r for r in csv.DictReader(open(ROOT / "data" / "ontology" / "intents_map.csv", encoding="utf-8"))}
canon = {int(r["idx"]): r for r in csv.DictReader(open(ROOT / "data" / "raw" / "banking77_es_canonico.csv", encoding="utf-8"))
         if r["split"] == "test"}
frases = []
for row in csv.DictReader(open(ROOT / "artifacts" / "evaluation" / "retrieval_intents_v2" / "frases_usadas.csv", encoding="utf-8")):
    r, it = canon[int(row["idx"])], row["intent"]
    frases.append({"frase": r["frase_es"], "intent": it, "familia": imap[it]["familia"], "gold_guia": imap[it]["guia_id"],
                   "gold": set(imap[it]["secciones"].split(";"))})
ctrl = read_jsonl(ROOT / "data" / "control" / "casos_demo.jsonl")
R = Retriever()
res = {"etiqueta": a.etiqueta, "n_chunks": len(R.chunks) if hasattr(R, "chunks") else None, "configs": {}}
for mode, k, anc, hp in CONFIGS:
    name = f"{mode}_k{k}{'_anclas' if anc else ''}"
    rows, fam, intent = [], collections.defaultdict(list), collections.defaultdict(list)
    for x in frases:
        ids = [c["chunk_id"] for c in R.search(x["frase"], k=k, mode=mode, anclas=anc)]
        docs = {i.split("-")[0] for i in ids}
        row = {"guia": x["gold_guia"] in docs, "seccion": len(x["gold"] & set(ids)) / len(x["gold"])}
        rows.append(row), fam[x["familia"]].append(row), intent[x["intent"]].append(row)
    agg = lambda rs: {m: round(sum(r[m] for r in rs) / len(rs), 3) for m in ("guia", "seccion")}  # noqa: E731
    crow = []
    for c in ctrl:
        ids = [x["chunk_id"] for x in R.search(c["query"], c.get("history"), k=k, mode=mode, anclas=anc, history_policy=hp)]
        gmin = set(c["gold_minimo"])
        crow.append({"id": c["id"], "recall": round(len(set(c["gold_chunk_ids"]) & set(ids)) / len(c["gold_chunk_ids"]), 3),
                     "minimo_ok": gmin <= set(ids) if gmin else None, "got": ids})
    res["configs"][name] = {"frases760": agg(rows), "por_familia": {f: agg(v) for f, v in sorted(fam.items())},
                            "por_intent": {i: agg(v) for i, v in sorted(intent.items())},
                            "control_minimo_ok": sum(bool(x["minimo_ok"]) for x in crow if x["minimo_ok"] is not None),
                            "control_n": sum(x["minimo_ok"] is not None for x in crow),
                            "control_recall": round(sum(x["recall"] for x in crow) / len(crow), 3), "control": crow}
    c = res["configs"][name]
    print(f"{a.etiqueta} {name}: guía {c['frases760']['guia']} sección {c['frases760']['seccion']} | control mín "
          f"{c['control_minimo_ok']}/{c['control_n']} recall {c['control_recall']}")
(OUT / f"{a.etiqueta}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
