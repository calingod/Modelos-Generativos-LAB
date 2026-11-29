import sys, json, csv, random, collections
from pathlib import Path
ROOT = Path.cwd(); sys.path.insert(0, str(ROOT / "src"))
from evaluate import paired_diff_ci, bootstrap_ci
from common import read_jsonl
E = ROOT / "artifacts" / "evaluation"; OUT = E / "comparacion_v1_v2"
g1 = [g for g in read_jsonl(E / "diag_val_gold_v1" / "generations.jsonl") if g["condition"] == "B"]
gA = [g for g in read_jsonl(E / "diag_val_gold_v1" / "generations.jsonl") if g["condition"] == "A"]
g2 = [g for g in read_jsonl(E / "diag_val_gold_v2" / "generations.jsonl") if g["condition"] == "B"]
assert sorted(x["id"] for x in g1) == sorted(x["id"] for x in g2)
ev1 = read_jsonl(E / "diag_val_gold_v1" / "evidence.jsonl"); ev2 = read_jsonl(E / "diag_val_gold_v2" / "evidence.jsonl")
same_ev = {e["id"]: [c["chunk_id"] for c in e["contexts"]] for e in ev1} == {e["id"]: [c["chunk_id"] for c in e["contexts"]] for e in ev2}
KEYS = ["adecuacion_auto","cobertura_pasos","citas_validas","tiene_cita","aclaracion_ok","pregunta_innecesaria","importes_conservados","accion_falsa"]
res = {"misma_evidencia": same_ev, "n": len(g2), "metricas": {}, "por_categoria": {}, "por_accion": {}}
for k in KEYS:
    res["metricas"][k] = {"base_A": bootstrap_ci(gA, k), "v1_B": bootstrap_ci(g1, k), "v2_B": bootstrap_ci(g2, k),
                          "v2_menos_v1": paired_diff_ci(g1, g2, k), "v2_menos_base": paired_diff_ci(gA, g2, k)}
for name, rows in (("base_A", gA), ("v1_B", g1), ("v2_B", g2)):
    for fld, dst in (("category", "por_categoria"), ("expected_action", "por_accion")):
        d = collections.defaultdict(list)
        for r in rows: d[r[fld]].append(r["adecuacion_auto"])
        for c, v in d.items(): res[dst].setdefault(c, {})[name] = f"{sum(v)}/{len(v)}"
for name, rows in (("base_A", gA), ("v1_B", g1), ("v2_B", g2)):
    res.setdefault("rendimiento", {})[name] = {k: round(sum(r[k] for r in rows)/len(rows), 3) for k in ("ttft_s","total_s","new_tokens")}
    res["rendimiento"][name]["tok_por_s"] = round(sum(r["new_tokens"] for r in rows)/sum(r["total_s"] for r in rows), 2)
(OUT / "comparacion.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
# hoja ciega v1B vs v2B (orden aleatorio fijo, semilla 42)
rnd = random.Random(42); ev = {e["id"]: e["contexts"] for e in ev2}; m1 = {g["id"]: g for g in g1}
recs = {r["id"]: r for r in read_jsonl(ROOT / "data" / "processed" / "validation.jsonl")}
with open(OUT / "revision_ciega_v1_vs_v2.csv", "w", newline="", encoding="utf-8-sig") as f, open(OUT / "clave_ciega_v1_vs_v2.csv", "w", newline="", encoding="utf-8-sig") as k:
    w = csv.writer(f); kw = csv.writer(k)
    w.writerow(["id","consulta","evidencia","respuesta_1","respuesta_2","adecuada_1(0/1)","fidelidad_1(0-1)","citas_respaldan_1(0/1)","adecuada_2(0/1)","fidelidad_2(0-1)","citas_respaldan_2(0/1)","preferida(1/2/empate)","revisor","comentario"])
    kw.writerow(["id","respuesta_1","respuesta_2"])
    for g in g2:
        pair = [("v1", m1[g["id"]]["text"]), ("v2", g["text"])]; rnd.shuffle(pair)
        evtxt = "\n".join(f"[{c['chunk_id']}] {c['text']}" for c in ev[g["id"]])
        w.writerow([g["id"], recs[g["id"]]["query"], evtxt, pair[0][1], pair[1][1]] + [""]*9)
        kw.writerow([g["id"], pair[0][0], pair[1][0]])
print(json.dumps(res, ensure_ascii=False, indent=1))
