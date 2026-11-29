"""Flujo de revisión humana del dataset.

  export: genera una hoja CSV (abrir en Excel/Sheets) con consulta, evidencia y respuesta.
  import: aplica las decisiones del CSV (approved / rejected / in_review, revisor,
          respuesta corregida) y escribe un JSONL revisado en data/raw/.

  python src/review.py export --input data/raw/seed_academico_v1.jsonl --out data/raw/revision_seed_v1.csv
  python src/review.py import --input data/raw/seed_academico_v1.jsonl --csv data/raw/revision_seed_v1.csv \
         --out data/raw/seed_academico_v1_revisado.jsonl
Después de importar, mueva o elimine el JSONL de borradores para no duplicar ids
(prepare_data.py deduplica por consulta y conserva el primero que encuentre).
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import cited_ids, read_jsonl, write_jsonl  # noqa: E402

COLS = ["id", "scenario_group", "language_variant", "expected_action", "historial", "query", "evidencia",
        "expected_response", "required_steps", "decision", "reviewer", "respuesta_corregida", "comentario"]


def export(args):
    rows = read_jsonl(Path(args.input))
    with open(args.out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({
                "id": r["id"], "scenario_group": r["scenario_group"], "language_variant": r["language_variant"],
                "expected_action": r["expected_action"],
                "historial": " || ".join(f"{t['role']}: {t['content']}" for t in r.get("history", [])),
                "query": r["query"],
                "evidencia": "\n".join(f"[{c['chunk_id']}] {c['text']}" for c in r["contexts"]),
                "expected_response": r["expected_response"],
                "required_steps": " | ".join(r.get("required_steps", [])),
                "decision": "", "reviewer": "", "respuesta_corregida": "", "comentario": "",
            })
    print(f"{len(rows)} filas -> {args.out}. Complete decision (approved/rejected/in_review) y reviewer.")


def import_(args):
    rows = {r["id"]: r for r in read_jsonl(Path(args.input))}
    changed = 0
    with open(args.csv, encoding="utf-8-sig") as f:
        for d in csv.DictReader(f):
            r = rows.get(d["id"])
            dec = (d.get("decision") or "").strip().lower()
            if not r or not dec:
                continue
            if dec not in {"approved", "rejected", "in_review"}:
                raise SystemExit(f"decision inválida en {d['id']}: {dec}")
            if dec == "approved" and not d.get("reviewer", "").strip():
                raise SystemExit(f"{d['id']}: un registro aprobado necesita reviewer")
            new = (d.get("respuesta_corregida") or "").strip()
            if new:
                ctx = {c["chunk_id"] for c in r["contexts"]}
                bad = [c for c in cited_ids(new) if c not in ctx]
                if bad:
                    raise SystemExit(f"{d['id']}: la respuesta corregida cita fragmentos ausentes {bad}")
                r["expected_response_original"] = r["expected_response"]
                r["expected_response"] = new
            r["review_status"] = dec
            r["reviewer"] = d.get("reviewer", "").strip() or None
            if d.get("comentario"):
                r["review_comment"] = d["comentario"]
            changed += 1
    write_jsonl(Path(args.out), rows.values())
    print(f"{changed} registros actualizados -> {args.out}")


# ------------------------------------------------------------------ v2 (28-11-2026): hojas ampliadas con doble revisión
# Ver data/review/INSTRUCCIONES_REVISION.md. Columnas de solo lectura + columnas corregibles (*_corregid*) + decisiones.
COLS_V2 = ["id", "scenario_group", "variante", "split", "tipo_caso", "category", "familia", "intent", "language_variant",
           "source_dataset", "source_ids", "source_text", "query", "context_source", "gold_en_contexts", "gold_chunk_ids",
           "evidencia", "expected_action", "missing_fields", "required_steps", "step_checks", "expected_response",
           "revisor_1", "decision_1", "revisor_2", "decision_2", "decision_final",
           "query_corregida", "intent_corregido", "gold_chunk_ids_corregidos", "expected_action_corregida",
           "missing_fields_corregidos", "required_steps_corregidos", "step_checks_corregidos", "respuesta_corregida", "comentario"]
ACTIONS = {"orientar", "orientar_y_aclarar", "aclarar", "derivar"}
DECISIONS = {"approved", "rejected", "in_review"}


def _j(v):
    import json
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else ("" if v is None else str(v))


def export_v2(rows: list[dict], out: Path, v3_col: bool = False) -> int:
    """v3_col=True añade al final la columna de solo lectura `correccion_v3` (motivo del alta o de la reescritura del
    29-11-2026, más `context_source_original` si cambió). Solo se usa en las hojas de train y validation."""
    import json
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLS_V2 + (["correccion_v3"] if v3_col else []))
        w.writeheader()
        for r in rows:
            w.writerow({
                "id": r["id"], "scenario_group": r["scenario_group"], "variante": r.get("variant", ""), "split": r["split"],
                "tipo_caso": r.get("tipo_caso", ""), "category": r.get("category", ""), "familia": _j(r.get("familia")),
                "intent": _j(r.get("intent")), "language_variant": r.get("language_variant", ""),
                "source_dataset": r.get("source_dataset", ""), "source_ids": " | ".join(r.get("source_ids", [])),
                "source_text": " || ".join(r["source_text"]) if isinstance(r.get("source_text"), list) else r.get("source_text", ""),
                "query": r["query"], "context_source": r.get("context_source", ""), "gold_en_contexts": _j(r.get("gold_en_contexts")),
                "gold_chunk_ids": " ".join(r.get("gold_chunk_ids", [])) or ("(referencia) " + " ".join(r.get("gold_chunk_ids_referencia", []))
                                                                            if r.get("gold_chunk_ids_referencia") else ""),
                "evidencia": "\n".join(f"[{c['chunk_id']}]{' (gold)' if c['chunk_id'] in r.get('gold_chunk_ids', []) else ''} {c['text']}"
                                       for c in r["contexts"]) or "(sin evidencia)",
                "expected_action": r["expected_action"], "missing_fields": " ".join(r.get("missing_fields", [])),
                "required_steps": " | ".join(r.get("required_steps", [])),
                "step_checks": json.dumps(r.get("step_checks", []), ensure_ascii=False) if r.get("step_checks") else "",
                "expected_response": r["expected_response"],
                **({"correccion_v3": " ".join(r.get("correccion_v3", [])) + (
                    f" (antes: {r['context_source_original']})" if r.get("context_source_original") else "")} if v3_col else {}),
            })
    return len(rows)


def import_v2(args):
    """Aplica las decisiones y correcciones de una hoja v2 sobre un JSONL (p. ej. data/raw/dataset_v2.jsonl)."""
    import json
    import re
    from common import chunk_index
    corpus = set(chunk_index())
    rows = {r["id"]: r for r in read_jsonl(Path(args.input))}
    changed, errors = 0, []
    with open(args.csv, encoding="utf-8-sig") as f:
        for d in csv.DictReader(f):
            r = rows.get(d["id"])
            dec = (d.get("decision_final") or "").strip().lower()
            if not r or not dec:
                continue
            e = []
            if dec not in DECISIONS:
                e.append(f"decision_final inválida: {dec}")
            names = [(d.get("revisor_1") or "").strip(), (d.get("revisor_2") or "").strip()]
            # Test: doble revisión obligatoria. Muestras de train/validation y robustez: basta un revisor (decisión del equipo).
            if dec == "approved" and r["split"] == "test" and (not all(names) or names[0].lower() == names[1].lower()):
                e.append("approved en test necesita dos revisores distintos con nombre")
            if dec == "approved" and r["split"] != "test" and not any(names):
                e.append("approved necesita al menos un revisor con nombre (revisor_1)")
            new = {}
            if (d.get("query_corregida") or "").strip():
                new["query"] = d["query_corregida"].strip()
            if (d.get("intent_corregido") or "").strip():
                v = d["intent_corregido"].strip()
                new["intent"] = json.loads(v) if v.startswith("[") else v
            if (d.get("gold_chunk_ids_corregidos") or "").strip():
                g = d["gold_chunk_ids_corregidos"].split()
                bad = [x for x in g if x not in corpus]
                if bad:
                    e.append(f"gold inexistente en el corpus: {bad}")
                new["gold_chunk_ids"] = g
            if (d.get("expected_action_corregida") or "").strip():
                v = d["expected_action_corregida"].strip()
                if v not in ACTIONS:
                    e.append(f"expected_action inválida: {v}")
                new["expected_action"] = v
            if (d.get("missing_fields_corregidos") or "").strip():
                new["missing_fields"] = [x for x in re.split(r"[\s,;]+", d["missing_fields_corregidos"].strip()) if x and x != "-"]
            if (d.get("required_steps_corregidos") or "").strip():
                new["required_steps"] = [x.strip() for x in d["required_steps_corregidos"].split("|") if x.strip()]
            if (d.get("step_checks_corregidos") or "").strip():
                try:
                    sc = json.loads(d["step_checks_corregidos"])
                    for pats in sc:
                        for p in pats:
                            re.compile(p)
                    new["step_checks"] = sc
                except Exception as ex:  # noqa: BLE001
                    e.append(f"step_checks_corregidos no es JSON de listas de regex válido: {ex}")
            resp = (d.get("respuesta_corregida") or "").strip()
            if resp:
                ctx = {c["chunk_id"] for c in r["contexts"]}
                bad = [c for c in cited_ids(resp) if c not in ctx]
                if bad:
                    e.append(f"la respuesta corregida cita fragmentos ausentes de contexts: {bad}")
                new["expected_response"] = resp
            if e:
                errors.append(f"{d['id']}: " + " | ".join(e))
                continue
            if "expected_response" in new:
                r["expected_response_original"] = r["expected_response"]
            if new:
                r.setdefault("correcciones_revision", []).append(sorted(new))
            r.update(new)
            # la respuesta (original o corregida) debe pasar sus propios step_checks en validation/test/robustez
            if r["split"] in ("validation", "test", "robustez") and r.get("step_checks"):
                import unicodedata
                t = "".join(ch for ch in unicodedata.normalize("NFKD", r["expected_response"].lower()) if not unicodedata.combining(ch))
                fails = [p for pats in r["step_checks"] for p in pats if not re.search(p, t)]
                if fails:
                    errors.append(f"{d['id']}: la respuesta no pasa sus step_checks {fails}")
                    continue
            r["review_status"] = dec
            r["reviewer"] = " / ".join(x for x in names if x) or None
            if d.get("comentario"):
                r["review_comment"] = d["comentario"]
            changed += 1
    if errors:
        print("\n".join(errors))
        raise SystemExit(f"{len(errors)} filas con errores: no se escribió nada. Corrija la hoja y vuelva a importar.")
    write_jsonl(Path(args.out), rows.values())
    print(f"{changed} registros actualizados -> {args.out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export"); e.add_argument("--input", required=True); e.add_argument("--out", required=True)
    i = sub.add_parser("import"); i.add_argument("--input", required=True); i.add_argument("--csv", required=True); i.add_argument("--out", required=True)
    e2 = sub.add_parser("export-v2"); e2.add_argument("--input", required=True); e2.add_argument("--out", required=True)
    i2 = sub.add_parser("import-v2"); i2.add_argument("--input", required=True); i2.add_argument("--csv", required=True); i2.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.cmd == "export":
        export(a)
    elif a.cmd == "import":
        import_(a)
    elif a.cmd == "export-v2":
        print(export_v2(read_jsonl(Path(a.input)), Path(a.out)), "filas ->", a.out)
    else:
        import_v2(a)
