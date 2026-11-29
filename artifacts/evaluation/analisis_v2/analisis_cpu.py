"""Análisis en CPU (sin GPU, sin test.jsonl): A(base) vs B(v2), tabla de recuperación y diagnóstico de combinados.
Ejecutar desde la raíz:  .\.venv\Scripts\python.exe artifacts/evaluation/analisis_v2/analisis_cpu.py
"""
import collections, json, re, sys
from pathlib import Path
ROOT = Path.cwd(); sys.path.insert(0, str(ROOT / "src"))
from common import chunk_index, format_evidence, read_jsonl
from evaluate import bootstrap_ci, norm, paired_diff_ci

E = ROOT / "artifacts" / "evaluation"; OUT = E / "analisis_v2"
val = {r["id"]: r for r in read_jsonl(ROOT / "data" / "processed" / "validation.jsonl")}
gA = [g for g in read_jsonl(E / "diag_val_gold_v1" / "generations.jsonl") if g["condition"] == "A"]
gB = [g for g in read_jsonl(E / "diag_val_gold_v2" / "generations.jsonl") if g["condition"] == "B"]
KEYS = ["adecuacion_auto", "cobertura_pasos", "citas_validas", "tiene_cita", "aclaracion_ok",
        "pregunta_innecesaria", "importes_conservados", "accion_falsa"]
res = {"global": {}, "por_categoria": {}}
for k in KEYS:
    res["global"][k] = {"A": bootstrap_ci(gA, k), "B": bootstrap_ci(gB, k), "B_menos_A": paired_diff_ci(gA, gB, k)}
for cat in sorted({g["category"] for g in gB}):
    a = [g for g in gA if g["category"] == cat]; b = [g for g in gB if g["category"] == cat]
    res["por_categoria"][cat] = {k: {"A": bootstrap_ci(a, k), "B": bootstrap_ci(b, k), "B_menos_A": paired_diff_ci(a, b, k)}
                                 for k in ["adecuacion_auto", "cobertura_pasos", "tiene_cita", "importes_conservados"]}

# ---------------- recuperación
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-1.5B-Instruct", revision="989aa7980e4cf806f80c7fef2b1adb7bc71aa306")
ch = chunk_index()
ret = {}
for tag, f in [("dense k4", "k4"), ("dense k6", "k6"), ("hybrid k4", "hybrid_k4"), ("hybrid k6", "hybrid_k6"), ("doc", "doc")]:
    d = json.loads((E / f"retrieval_validation_{f}.json").read_text(encoding="utf-8"))
    rows = d["rows"]; percat = collections.defaultdict(list)
    toks = []
    for r in rows:
        percat[val[r["id"]]["category"]].append(r)
        toks.append(len(tok(format_evidence([ch[c] for c in r["got"]]))["input_ids"]))
    ret[tag] = {"recall": d["recall_at_k"], "completa": d["full_recall_rate"], "frag_medios": d["mean_chunks"],
                "tokens_evidencia_medios": round(sum(toks) / len(toks), 1), "tokens_evidencia_max": max(toks),
                "por_categoria": {c: {"recall": round(sum(x["recall"] for x in v) / len(v), 3),
                                      "completa": f"{sum(x['recall'] == 1.0 for x in v)}/{len(v)}"} for c, v in sorted(percat.items())}}
gold_toks = [len(tok(format_evidence(r["contexts"]))["input_ids"]) for r in val.values()]
ret["_gold_entrenamiento"] = {"tokens_evidencia_medios": round(sum(gold_toks) / len(gold_toks), 1), "tokens_evidencia_max": max(gold_toks)}
res["recuperacion"] = ret

# ---------------- diagnóstico combinados (v2, B)
cb = []
for g in gB:
    if g["category"] != "incidentes_combinados":
        continue
    r = val[g["id"]]; t = norm(g["text"])
    fails = [{"paso": s, "patrones": p, "falla": [x for x in p if not re.search(x, t)]}
             for s, p in zip(r["required_steps"], r["step_checks"]) if not all(re.search(x, t) for x in p)]
    cb.append({"id": g["id"], "new_tokens": g["new_tokens"], "cortada_384": g["new_tokens"] >= 384,
               "tokens_referencia": len(tok(r["expected_response"])["input_ids"]),
               "cobertura": g["cobertura_pasos"], "pasos_fallidos": fails, "respuesta": g["text"],
               "query": r["query"], "referencia": r["expected_response"]})
res["combinados_val_v2"] = cb
# tokens de las respuestas de referencia combinadas (train + validation; nunca test)
ref = {}
for sp in ("train", "validation"):
    for r in read_jsonl(ROOT / "data" / "processed" / f"{sp}.jsonl"):
        ref.setdefault(r["category"], []).append(len(tok(r["expected_response"])["input_ids"]))
res["tokens_referencia_por_categoria"] = {c: {"n": len(v), "media": round(sum(v) / len(v), 1), "max": max(v),
                                              "p90": sorted(v)[int(0.9 * len(v)) - 1]} for c, v in ref.items()}
res["new_tokens_v2_por_categoria"] = {c: {"media": round(sum(g["new_tokens"] for g in gB if g["category"] == c) / 4, 1),
                                          "max": max(g["new_tokens"] for g in gB if g["category"] == c),
                                          "n_384": sum(g["new_tokens"] >= 384 for g in gB if g["category"] == c)}
                                      for c in sorted({g["category"] for g in gB})}
(OUT / "analisis_cpu.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok ->", OUT / "analisis_cpu.json")
