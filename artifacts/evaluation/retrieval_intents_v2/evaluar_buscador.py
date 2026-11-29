"""Evaluación del buscador por intención (gold automático desde data/ontology/intents_map.csv).

Ejecutar desde la raíz (después de: python src/retrieval.py build --revision 614241f622f53c4eeff9890bdc4f31cfecc418b3):
  .\\.venv\\Scripts\\python.exe artifacts/evaluation/retrieval_intents_v2/evaluar_buscador.py

Frases: split *test* de BANKING77-es (data/raw/banking77_es_canonico.csv), hasta 10 por intención en_alcance=sí,
muestreadas con semilla fija. No usa data/processed/test.jsonl.
Gold de guía = guia_id de la intención; gold de sección = columna secciones.
Métricas: acierto de guía@k (la guía gold aparece entre los fragmentos recuperados), recall de sección@k
(fracción de secciones gold recuperadas) y recuperación completa de secciones.
Las frases usadas quedan en frases_usadas.csv: conviene excluirlas del test nuevo, porque las guías
podrían ajustarse mirando estos resultados.
"""
import collections
import csv
import json
import random
import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "src"))
from retrieval import Retriever  # noqa: E402

OUT = ROOT / "artifacts" / "evaluation" / "retrieval_intents_v2"
N_PER_INTENT, SEED = 10, 2026
CONFIGS = [("dense_k4", "dense", 4), ("dense_k6", "dense", 6), ("doc", "doc", 4)]

imap = {r["intent"]: r for r in csv.DictReader(open(ROOT / "data" / "ontology" / "intents_map.csv", encoding="utf-8"))}
canon = [r for r in csv.DictReader(open(ROOT / "data" / "raw" / "banking77_es_canonico.csv", encoding="utf-8"))
         if r["split"] == "test" and len(r["frase_es"].strip()) >= 6]
by_int = collections.defaultdict(list)
for r in canon:
    by_int[r["intent"]].append(r)
items = []
FIXED = OUT / "frases_usadas.csv"
if FIXED.exists():
    # Repeticiones (p. ej. después de ajustar las guías): exactamente las mismas frases que la primera medición.
    by_idx = {int(r["idx"]): r for r in canon}
    for row in csv.DictReader(open(FIXED, encoding="utf-8")):
        r, it = by_idx[int(row["idx"])], row["intent"]
        assert r["intent"] == it
        items.append({"idx": int(r["idx"]), "intent": it, "familia": imap[it]["familia"], "frase": r["frase_es"],
                      "gold_guia": imap[it]["guia_id"], "gold_secciones": imap[it]["secciones"].split(";")})
else:
    rng = random.Random(SEED)
    for it in sorted(imap):
        if imap[it]["en_alcance"] != "sí":
            continue
        pool = by_int[it]
        for r in sorted(rng.sample(pool, min(N_PER_INTENT, len(pool))), key=lambda x: int(x["idx"])):
            items.append({"idx": int(r["idx"]), "intent": it, "familia": imap[it]["familia"], "frase": r["frase_es"],
                          "gold_guia": imap[it]["guia_id"], "gold_secciones": imap[it]["secciones"].split(";")})
    with open(FIXED, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["split", "idx", "intent"])
        w.writerows([["test", x["idx"], x["intent"]] for x in items])

R = Retriever()
info = json.loads((ROOT / "artifacts" / "chroma" / "index_info.json").read_text(encoding="utf-8"))
res = {"n_frases": len(items), "n_intenciones": len({x["intent"] for x in items}), "semilla": SEED,
       "indice": {k: info[k] for k in ("embedder", "embedder_revision", "n_chunks")}, "configs": {}}
rows = []
for name, mode, k in CONFIGS:
    for x in items:
        got = R.search(x["frase"], k=k, mode=mode)
        ids = [c["chunk_id"] for c in got]
        docs = list(dict.fromkeys(i.split("-")[0] for i in ids))
        gs = set(x["gold_secciones"])
        rows.append({"config": name, **{kk: x[kk] for kk in ("idx", "intent", "familia", "frase", "gold_guia")},
                     "gold_secciones": x["gold_secciones"], "recuperado": ids, "guias_recuperadas": docs,
                     "acierto_guia": x["gold_guia"] in docs, "guia_top1": docs[0] == x["gold_guia"],
                     "recall_seccion": len(gs & set(ids)) / len(gs), "completa": gs <= set(ids), "n_frag": len(ids)})


def agg(rs):
    n = len(rs)
    return {"n": n, "acierto_guia": round(sum(r["acierto_guia"] for r in rs) / n, 3),
            "guia_top1": round(sum(r["guia_top1"] for r in rs) / n, 3),
            "recall_seccion": round(sum(r["recall_seccion"] for r in rs) / n, 3),
            "completa": round(sum(r["completa"] for r in rs) / n, 3),
            "frag_medios": round(sum(r["n_frag"] for r in rs) / n, 2)}


for name, _, _ in CONFIGS:
    rs = [r for r in rows if r["config"] == name]
    fam = collections.defaultdict(list)
    ints = collections.defaultdict(list)
    for r in rs:
        fam[r["familia"]].append(r)
        ints[r["intent"]].append(r)
    res["configs"][name] = {"global": agg(rs), "por_familia": {f: agg(v) for f, v in sorted(fam.items())},
                            "por_intencion": {i: agg(v) for i, v in sorted(ints.items())}}

# 10 peores intenciones según dense k6 (configuración recomendada): acierto de guía, luego recall de sección
pi = res["configs"]["dense_k6"]["por_intencion"]
worst = sorted(pi, key=lambda i: (pi[i]["acierto_guia"], pi[i]["recall_seccion"]))[:10]
res["peores_10_dense_k6"] = []
for i in worst:
    rs = [r for r in rows if r["config"] == "dense_k6" and r["intent"] == i]
    wrong = collections.Counter(g for r in rs if not r["acierto_guia"] for g in r["guias_recuperadas"][:1])
    top_chunks = collections.Counter(r["recuperado"][0] for r in rs)
    res["peores_10_dense_k6"].append({"intent": i, "familia": imap[i]["familia"], "guia": imap[i]["guia_id"],
                                      "secciones": imap[i]["secciones"], **pi[i],
                                      "dense_k4": res["configs"]["dense_k4"]["por_intencion"][i]["acierto_guia"],
                                      "doc": res["configs"]["doc"]["por_intencion"][i]["acierto_guia"],
                                      "top1_guia_en_fallos": dict(wrong.most_common(3)),
                                      "top1_fragmento": dict(top_chunks.most_common(3))})
(OUT / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
with open(OUT / "detalle.jsonl", "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
for name in res["configs"]:
    print(name, res["configs"][name]["global"])
print("peores:", [(w["intent"], w["acierto_guia"], w["recall_seccion"]) for w in res["peores_10_dense_k6"]])
