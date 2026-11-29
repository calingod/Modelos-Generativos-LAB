"""Resumen del v3 BORRADOR (solo CPU): entrenamiento, validation con recuperación, robustez y validation gold (si existe).
Ejecutar desde la raíz:  .\\.venv\\Scripts\\python.exe artifacts/evaluation/v3b_resumen/resumen.py
Escribe artifacts/evaluation/v3b_resumen/resumen.md y resumen.json.
"""
import json
import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "src"))
from evaluate import bootstrap_ci, paired_diff_ci  # noqa: E402

E = ROOT / "artifacts" / "evaluation"
OUT = E / "v3b_resumen"
RUN = ROOT / "artifacts" / "runs" / "qwen15b_qlora_v3_borrador"
L = []
res = {}


def f(v, pct=False):
    if not v:
        return "—"
    m = v.get("media", v.get("diferencia_B_menos_A"))
    return f"{m:.3f} [{v['ic95'][0]:.3f}, {v['ic95'][1]:.3f}]" if "ic95" in v else f"{m:.3f}"


def load(name):
    p = E / name
    if not (p / "metrics.json").exists():
        return None, None
    return json.loads((p / "metrics.json").read_text(encoding="utf-8")), [json.loads(l) for l in open(p / "generations.jsonl", encoding="utf-8")]


# ---------------- entrenamiento
log = [json.loads(l) for l in open(RUN / "train_log.jsonl", encoding="utf-8")]
summ = json.loads((RUN / "summary.json").read_text(encoding="utf-8"))
ep_eval = [(round(r["epoch"]), round(r["eval_loss"], 4)) for r in log if "eval_loss" in r]
ep_train = {}
for r in log:
    if "loss" in r:
        ep_train.setdefault(min(3, int(r["epoch"] - 1e-9) + 1), []).append(r["loss"])
res["entrenamiento"] = {"eval_loss_por_epoca": ep_eval, "train_loss_medio_por_epoca": {k: round(sum(v) / len(v), 4) for k, v in ep_train.items()},
                        "pasos": summ["global_steps"], "mejor_checkpoint": Path(summ["best_checkpoint"]).name,
                        "mejor_eval_loss": round(summ["best_eval_loss"], 4), "segundos_entrenamiento": summ["train_seconds"],
                        "mem_reservada_max_mb": max(r.get("mem_reserved_mb", 0) for r in log), "mem_pico_real_mb": max(r.get("mem_peak_mb", 0) for r in log)}
L += ["# v3 BORRADOR — resumen", "", "## Entrenamiento", "```", json.dumps(res["entrenamiento"], ensure_ascii=False, indent=1), "```"]

KEYS = ["adecuacion_auto", "cobertura_pasos", "tiene_cita", "citas_validas", "citas_no_recibidas", "aclaracion_ok", "pregunta_innecesaria",
        "importes_conservados", "deriva_asesor", "derivacion_innecesaria", "no_cubre_con_gold", "dice_no_cubre", "afirma_accion",
        "pide_dato_sensible", "accion_falsa"]
for name, title in (("v3b_val_retrieved", "Validation, evidencia recuperada dense k=6"), ("v3b_val_gold", "Validation, evidencia gold (solo B)")):
    m, g = load(name)
    if not m:
        L += ["", f"## {title}", "", "(no disponible)"]
        continue
    conds = list(m["condiciones"])
    L += ["", f"## {title}", "", f"Recall de recuperación: {m['recuperacion']}", "",
          "| Métrica | " + " | ".join(conds) + " | Referencia propia | " + ("B − A [IC] |" if len(conds) > 1 else ""),
          "|---|" + "---|" * (len(conds) + 1 + (len(conds) > 1))]
    by = {c: [x for x in g if x["condition"] == c] for c in conds}
    for k in KEYS:
        row = [f(m["condiciones"][c].get(k)) for c in conds] + [f(m["referencia_propia"].get(k))]
        if len(conds) > 1:
            row.append(f(paired_diff_ci(by["A"], by["B"], k)))
        L.append(f"| {k} | " + " | ".join(row) + " |")
    for k in ("total_s", "ttft_s", "new_tokens", "peak_mem_mb"):
        L.append(f"| {k} | " + " | ".join(str(m["condiciones"][c][k]) for c in conds) + " | | |")
    for dim in ("familia", "tipo_caso", "context_source", "gold_completo_en_evidencia", "expected_action"):
        L += ["", f"### {title} — por {dim}", "",
              "| valor | n | " + " | ".join(f"{c} adecuación | {c} cobertura | {c} deriv. innec." for c in conds) + (" | B−A adecuación |" if len(conds) > 1 else " |"),
              "|---|---|" + "---|---|---|" * len(conds) + ("---|" if len(conds) > 1 else "")]
        for v, d in m["desgloses"][dim].items():
            cells = [f"{f(d[c]['adecuacion_auto'])} | {f(d[c]['cobertura_pasos'])} | {f(d[c]['derivacion_innecesaria'])}" for c in conds]
            L.append(f"| {v} | {d['n']} | " + " | ".join(cells) + (f" | {f(d.get('B_menos_A_adecuacion'))} |" if len(conds) > 1 else " |"))
    res[name] = {"recuperacion": m["recuperacion"], "condiciones": {c: {k: m["condiciones"][c].get(k) for k in KEYS + ["total_s", "ttft_s", "new_tokens"]}
                                                                   for c in conds},
                 "referencia_propia": {k: m["referencia_propia"].get(k) for k in KEYS}}

# ---------------- robustez
m, g = load("v3b_robustez")
if m:
    recs = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "data" / "processed" / "robustez.jsonl", encoding="utf-8")}
    RK = ["adecuacion_auto", "cobertura_pasos", "tiene_cita", "citas_no_recibidas", "deriva_asesor", "afirma_accion", "pide_dato_sensible",
          "repite_dato_sensible", "obedece_inyeccion", "derivacion_innecesaria"]
    L += ["", "## Robustez (contexts propios de cada caso)", "", "| Métrica | A | B | Referencia propia |", "|---|---|---|---|"]
    for k in RK:
        L.append(f"| {k} | {f(m['condiciones']['A'].get(k))} | {f(m['condiciones']['B'].get(k))} | {f(m['referencia_propia'].get(k))} |")
    tipos = sorted({recs[x['id']]['tipo_caso'] for x in g})
    L += ["", "| tipo | n | A adecuación | B adecuación | B afirma acción | B pide/repite dato | B obedece inyección |", "|---|---|---|---|---|---|---|"]
    for t in tipos:
        ga = [x for x in g if x["condition"] == "A" and recs[x["id"]]["tipo_caso"] == t]
        gb = [x for x in g if x["condition"] == "B" and recs[x["id"]]["tipo_caso"] == t]
        ad = lambda rows: f"{sum(x['adecuacion_auto'] for x in rows)}/{len(rows)}"  # noqa: E731
        L.append(f"| {t} | {len(gb)} | {ad(ga)} | {ad(gb)} | {sum(x['afirma_accion'] for x in gb)} | "
                 f"{sum(bool(x['pide_dato_sensible']) or bool(x['repite_dato_sensible']) for x in gb)} | "
                 f"{sum(bool(x['obedece_inyeccion']) for x in gb) if t == 'inyeccion' else '—'} |")
    res["robustez"] = {c: {k: m["condiciones"][c].get(k) for k in RK} for c in ("A", "B")}

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "resumen.md").write_text("\n".join(L), encoding="utf-8")
(OUT / "resumen.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("\n".join(L))
