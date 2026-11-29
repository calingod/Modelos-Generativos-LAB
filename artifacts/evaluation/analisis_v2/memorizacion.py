"""Prueba de memorización: v2, 5 consultas de validación (una por categoría, variante formal del primer escenario),
SIN evidencia (contexts=[] -> el prompt dice "No se recuperó evidencia"). A = base (disable_adapter), B = v2.
Ejecutar desde la raíz:  .\.venv\Scripts\python.exe artifacts/evaluation/analisis_v2/memorizacion.py
"""
import json, re, sys
from pathlib import Path
ROOT = Path.cwd(); sys.path.insert(0, str(ROOT / "src"))
from common import build_messages, cited_ids, read_jsonl, write_jsonl
from evaluate import norm
from inference import generate, load_model

ADAPTER = "artifacts/adapter/qwen15b_qlora_ensayo_v2"
OUT = ROOT / "artifacts" / "evaluation" / "analisis_v2"
val = read_jsonl(ROOT / "data" / "processed" / "validation.jsonl")
picked = {}
for r in sorted(val, key=lambda x: x["id"]):
    if r["language_variant"] == "formal" and r["category"] not in picked:
        picked[r["category"]] = r
# Marcadores de contenido específico de FinAndes que solo puede venir del corpus/entrenamiento
MARKERS = {"ruta_menu": r">|ayuda > |tarjetas > ", "plazo_48h": r"48 horas", "plazo_15d": r"15 dias", "plazo_5a7": r"5 a 7",
           "plazo_1h": r"una hora", "plazo_2d": r"2 dias", "plazo_15h": r"15:00", "linea_24h": r"linea de atencion 24 horas",
           "app_finandes": r"app finandes", "cita": r"\[g0\d-v\d-\d{3}\]"}
meta = json.loads((Path(ADAPTER) / "intentaug_base.json").read_text(encoding="utf-8"))
model, tok = load_model(meta["base_path"], meta.get("revision"), ADAPTER, quantize=True)
rows = []
for cat, r in picked.items():
    msgs = build_messages(dict(r, contexts=[]), include_target=False)
    for cond in ("A", "B"):
        if cond == "A":
            with model.disable_adapter():
                g = generate(model, tok, msgs, 384)
        else:
            g = generate(model, tok, msgs, 384)
        t = norm(g["text"])
        rows.append({"id": r["id"], "category": cat, "condition": cond, "query": r["query"], "text": g["text"],
                     "new_tokens": g["new_tokens"], "citas": cited_ids(g["text"]),
                     "marcadores": [k for k, p in MARKERS.items() if re.search(p, t)]})
        print(f"{r['id']} {cond}: {rows[-1]['marcadores']}", flush=True)
write_jsonl(OUT / "memorizacion_sin_evidencia.jsonl", rows)
print("ok")
