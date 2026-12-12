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
import collections
import csv
import json
import re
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
    if getattr(args, "por_revisor", None):
        # opción adicional: combina los archivos de data/review/por_revisor/ (ver combine_por_revisor); la hoja maestra
        # (--csv) solo aporta el nombre de la hoja y las columnas de solo lectura
        sheet_rows, struct_errors, discrepancias, avisos = combine_por_revisor(Path(args.csv), Path(args.por_revisor))
        report_combination(discrepancias, avisos, getattr(args, "discrepancias", None))
        if struct_errors:
            print("\n".join(struct_errors))
            raise SystemExit(f"{len(struct_errors)} errores en los archivos por revisor: no se escribió nada.")
    else:
        with open(args.csv, encoding="utf-8-sig") as f:
            sheet_rows = list(csv.DictReader(f))
    for d in sheet_rows:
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
        new, e2 = parse_corrections(d, r, corpus)
        e += e2
        if e:
            errors.append(f"{d['id']}: " + " | ".join(e))
            continue
        if "expected_response" in new:
            r["expected_response_original"] = r["expected_response"]
        if new:
            r.setdefault("correcciones_revision", []).append(sorted(new))
        r.update(new)
        # la respuesta (original o corregida) debe pasar sus propios step_checks en validation/test/robustez
        fails = step_check_failures(r)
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


def step_check_failures(r: dict) -> list[str]:
    """Patrones de step_checks que la respuesta de referencia no cumple (solo validation, test y robustez)."""
    import re
    import unicodedata
    if r.get("split") not in ("validation", "test", "robustez") or not r.get("step_checks"):
        return []
    t = "".join(ch for ch in unicodedata.normalize("NFKD", r["expected_response"].lower()) if not unicodedata.combining(ch))
    return [p for pats in r["step_checks"] for p in pats if not re.search(p, t)]


def parse_corrections(d: dict, r: dict, corpus: set) -> tuple[dict, list[str]]:
    """Columnas *_corregid* de una fila de hoja v2 -> (campos nuevos del registro, errores)."""
    import json
    import re
    e, new = [], {}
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
    return new, e


# ------------------------------------------------------- revisión por revisor vía GitHub (29-11-2026)
# Cada revisor edita solo data/review/por_revisor/<hoja>_<nombre>.csv; las hojas de data/review/ son las maestras y no se
# editan. Reparto: data/review/INSTRUCCIONES_REVISION.md (R1–R4 = REVISORES, en ese orden).
REVISORES = ["Marlon", "Jose", "Anabel", "Alonso"]
TEST_BLOQUES = [(1, 38, 0, 1), (39, 76, 2, 3), (77, 114, 1, 2), (115, 150, 3, 0)]  # (desde, hasta, revisor_1, revisor_2)
EDITABLES = COLS_V2[COLS_V2.index("revisor_1"):]
COMPARTIDAS = [c for c in EDITABLES if c not in ("revisor_1", "decision_1", "revisor_2", "decision_2", "comentario")]
REPARTO = "reparto.json"


def _read_sheet(path: Path) -> tuple[list[str], list[dict]]:
    """Lee un CSV guardado por Excel («CSV UTF-8»), con coma o punto y coma como separador."""
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise SystemExit(f"{path}: no está en UTF-8. Ábralo en Excel y guárdelo como «CSV UTF-8 (delimitado por comas)».")
    first = text.split("\n", 1)[0]
    delim = ";" if first.count(";") > first.count(",") else ","
    import io
    rd = csv.DictReader(io.StringIO(text, newline=""), delimiter=delim)
    return list(rd.fieldnames or []), list(rd)


def reparto_hoja(hoja: str, rows: list[dict]) -> dict:
    """{nombre: [{"id", "fila", "rol"}]}. Test: bloques T1–T4 con dos revisores; muestras: cuartos contiguos, un revisor."""
    out = {n: [] for n in REVISORES}
    if hoja.startswith("revision_test"):
        assert len(rows) == TEST_BLOQUES[-1][1], f"el reparto del test supone 150 filas y la hoja tiene {len(rows)}"
        for desde, hasta, r1, r2 in TEST_BLOQUES:
            # ningún escenario queda partido entre dos bloques (A y B siempre juntas)
            assert desde == 1 or rows[desde - 1]["scenario_group"] != rows[desde - 2]["scenario_group"], desde
            for i in range(desde, hasta + 1):
                out[REVISORES[r1]].append({"id": rows[i - 1]["id"], "fila": i, "rol": "revisor_1"})
                out[REVISORES[r2]].append({"id": rows[i - 1]["id"], "fila": i, "rol": "revisor_2"})
    else:
        n, k = len(rows), len(REVISORES)
        sizes = [n // k + (1 if j < n % k else 0) for j in range(k)]
        i = 0
        for j, size in enumerate(sizes):
            for _ in range(size):
                out[REVISORES[j]].append({"id": rows[i]["id"], "fila": i + 1, "rol": "revisor_1"})
                i += 1
    return out


def split_por_revisor(master: Path, out_dir: Path, force: bool = False) -> dict:
    """Escribe <hoja>_<nombre>.csv por revisor (mismas columnas que la maestra + `mi_rol`) y actualiza reparto.json.
    Se niega a sobrescribir un archivo por revisor que ya tenga algo escrito en las columnas editables."""
    from common import file_sha256
    hoja = master.stem
    cols, rows = _read_sheet(master)
    rep = reparto_hoja(hoja, rows)
    by_id = {r["id"]: r for r in rows}
    out_dir.mkdir(parents=True, exist_ok=True)
    for nombre, items in rep.items():
        fp = out_dir / f"{hoja}_{nombre}.csv"
        if fp.exists() and not force:
            _, old = _read_sheet(fp)
            if any((d.get(c) or "").strip() for d in old for c in EDITABLES):
                raise SystemExit(f"{fp} ya tiene revisiones: no se sobrescribe (use --forzar solo si está seguro)")
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=cols + ["mi_rol"])
            w.writeheader()
            for it in items:
                w.writerow({**by_id[it["id"]], "mi_rol": it["rol"]})
    meta = json.loads((out_dir / REPARTO).read_text(encoding="utf-8")) if (out_dir / REPARTO).exists() else {}
    meta[hoja] = {"maestra": master.name, "filas": len(rows), "sha256_maestra": file_sha256(master), "asignacion": rep}
    (out_dir / REPARTO).write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return {n: len(v) for n, v in rep.items()}


def combine_por_revisor(master: Path, por_dir: Path):
    """Combina los archivos por revisor de una hoja. Devuelve (filas, errores, discrepancias, avisos).

    - Test: revisor_1/decision_1 salen del archivo de quien tiene ese rol y revisor_2/decision_2 del otro. decision_final y las
      columnas *_corregid* solo se toman si coinciden o si las llenó uno solo; si los dos las llenaron distinto, quedan vacías
      (la fila no se importa) y se reportan como discrepancia. También se reporta decision_1 ≠ decision_2. Nada se resuelve aquí.
    - Muestras y robustez: todas las columnas editables salen del único revisor de la fila.
    - Errores (no se escribe nada): reparto ausente o desactualizado, archivo faltante, filas que faltan o sobran, una fila del
      test sin dos revisores distintos, o el mismo nombre en revisor_1 y revisor_2."""
    from common import file_sha256
    hoja = master.stem
    errors, disc, avisos = [], [], []
    meta_path = por_dir / REPARTO
    if not meta_path.exists() or hoja not in json.loads(meta_path.read_text(encoding="utf-8")):
        return [], [f"{meta_path}: no tiene el reparto de {hoja}; ejecute review.py split-v2"], [], []
    meta = json.loads(meta_path.read_text(encoding="utf-8"))[hoja]
    cols, rows = _read_sheet(master)
    if file_sha256(master) != meta["sha256_maestra"]:
        errors.append(f"{master.name} cambió después de dividirla: regenere los archivos por revisor antes de importar")
    asign = collections.defaultdict(list)  # id -> [(nombre, rol)]
    for nombre, items in meta["asignacion"].items():
        for it in items:
            asign[it["id"]].append((nombre, it["rol"]))
    if set(asign) != {r["id"] for r in rows}:
        errors.append(f"el reparto de {hoja} no cubre exactamente las filas de la maestra")
    is_test = hoja.startswith("revision_test")
    for i, owners in asign.items():
        roles = sorted(r for _, r in owners)
        if is_test and (len(owners) != 2 or len({n for n, _ in owners}) != 2 or roles != ["revisor_1", "revisor_2"]):
            errors.append(f"{i}: una fila del test necesita dos revisores distintos (revisor_1 y revisor_2); reparto: {owners}")
        if not is_test and len(owners) != 1:
            errors.append(f"{i}: en {hoja} cada fila tiene un solo revisor; reparto: {owners}")
    files = {}
    for nombre, items in meta["asignacion"].items():
        if not items:
            continue
        fp = por_dir / f"{hoja}_{nombre}.csv"
        if not fp.exists():
            errors.append(f"falta {fp.name}")
            continue
        _, frows = _read_sheet(fp)
        ids = [d.get("id", "") for d in frows]
        dup = {x for x in ids if ids.count(x) > 1}
        want = {it["id"] for it in items}
        if dup:
            errors.append(f"{fp.name}: filas repetidas {sorted(dup)[:5]}")
        if set(ids) - want:
            errors.append(f"{fp.name}: filas que no son de {nombre} {sorted(set(ids) - want)[:5]}")
        if want - set(ids):
            errors.append(f"{fp.name}: faltan {len(want - set(ids))} filas, p. ej. {sorted(want - set(ids))[:3]}")
        files[nombre] = {d["id"]: d for d in frows if d.get("id")}
        by_master = {r["id"]: r for r in rows}
        edited = sum(1 for d in frows if d.get("id") in by_master and any(
            " ".join((d.get(c) or "").split()) != " ".join((by_master[d["id"]].get(c) or "").split())
            for c in cols if c not in EDITABLES and c in d))
        if edited:
            avisos.append(f"{fp.name}: {edited} filas con cambios en columnas de solo lectura (se ignoran)")
    out = []
    for r in rows:
        d = dict(r)
        owners = asign.get(r["id"], [])
        get = lambda n: files.get(n, {}).get(r["id"], {})  # noqa: E731
        if not is_test:
            if owners:
                src = get(owners[0][0])
                d.update({c: (src.get(c) or "").strip() for c in EDITABLES})
            out.append(d)
            continue
        o = {rol: n for n, rol in owners}
        a, b = get(o.get("revisor_1")), get(o.get("revisor_2"))
        na, nb = o.get("revisor_1"), o.get("revisor_2")
        d["revisor_1"], d["decision_1"] = (a.get("revisor_1") or "").strip(), (a.get("decision_1") or "").strip()
        d["revisor_2"], d["decision_2"] = (b.get("revisor_2") or "").strip(), (b.get("decision_2") or "").strip()
        for who, src, other in ((na, a, "2"), (nb, b, "1")):
            if (src.get(f"revisor_{other}") or src.get(f"decision_{other}") or "").strip():
                avisos.append(f"{r['id']}: {who} llenó revisor_{other}/decision_{other}, que corresponden a su compañero (se ignora)")
        if d["revisor_1"] and d["revisor_2"] and d["revisor_1"].lower() == d["revisor_2"].lower():
            errors.append(f"{r['id']}: el mismo nombre en revisor_1 y revisor_2 ({d['revisor_1']})")
        if d["decision_1"] and d["decision_2"] and d["decision_1"].lower() != d["decision_2"].lower():
            disc.append({"id": r["id"], "columna": "decision_1/decision_2", na: d["decision_1"], nb: d["decision_2"],
                         "nota": "la pareja debe acordar decision_final"})
        unresolved = False
        for c in COMPARTIDAS:
            va, vb = (a.get(c) or "").strip(), (b.get(c) or "").strip()
            if va and vb and va != vb:
                disc.append({"id": r["id"], "columna": c, na: va, nb: vb, "nota": "sin resolver: la fila no se importa"})
                d[c] = ""
                unresolved = True
            elif bool(va) != bool(vb) and c == "decision_final":
                disc.append({"id": r["id"], "columna": c, na: va, nb: vb,
                             "nota": "solo un revisor llenó decision_final: la fila no se importa"})
                d[c] = ""
                unresolved = True
            else:
                d[c] = va or vb
        if unresolved:
            d["decision_final"] = ""
        coms = [f"{n}: {(s.get('comentario') or '').strip()}" for n, s in ((na, a), (nb, b)) if (s.get("comentario") or "").strip()]
        d["comentario"] = " | ".join(coms)
        out.append(d)
    return out, errors, disc, avisos


# ------------------------------------------------------- importación parcial por revisor (12-12-2026)
HOJAS_V2 = {"revision_test_v2": "dataset", "revision_train_muestra_v2": "dataset", "revision_val_muestra_v2": "dataset",
            "revision_robustez_v2": "robustez"}


_REMAP_CACHE: dict | None = None


def _remap_old_ids(text: str) -> str:
    """Las hojas de revisión citan los chunk_id de la versión de las guías vigente al exportarlas. Tras una revisión de
    guías (data/corpus/revision_guias/remap_*.json, versión vieja -> nueva, mismo número de sección) se traducen."""
    global _REMAP_CACHE
    if _REMAP_CACHE is None:
        _REMAP_CACHE = {}
        for f in sorted((Path(__file__).resolve().parents[1] / "data" / "corpus" / "revision_guias").glob("remap_*.json")):
            _REMAP_CACHE.update(json.loads(f.read_text(encoding="utf-8")))
    if not _REMAP_CACHE:
        return text
    return re.sub(r"\bG\d{2}-v\d+-\d{3}[a-z]?\b", lambda m: _REMAP_CACHE.get(m.group(0), m.group(0)), text)


def import_parcial(revisores: list[str], por_dir: Path, review_dir: Path, inputs: dict[str, Path], escribir: bool,
                   lider: str | None = None) -> dict:
    """Importa SOLO los archivos de `revisores` (sin exigir los de los demás). Por cada fila suya:

    - decisión = decision_1 o decision_2 según su rol (test) o decision_final (muestras y robustez);
    - si la decisión es `approved`, aplica sus correcciones (mismas validaciones que import-v2: gold en el corpus, acción
      válida, regex válidos, citas presentes en contexts y step_checks que la respuesta cumple);
    - si es `in_review`, NO aplica nada: guarda las correcciones como `correcciones_propuestas`;
    - test: el registro queda `in_review` (le falta el segundo revisor), aunque el revisor haya aprobado;
      muestras y robustez: `approved` o `in_review` (un revisor basta, decisión del equipo).
    Cada revisión queda en `revisiones` (revisor, hoja, rol, decisión, comentario, campos corregidos, aplicada o no).
    Idempotente: reimportar al mismo revisor reemplaza su entrada y no pisa `expected_response_original`.
    Test (12-12-2026, 10B): `approved` si dos revisores distintos aprobaron; si `lider` aprobó y el otro revisor dejó la fila
    `in_review`, decide el líder (`resolucion_lider`) y queda `approved`. Los revisores se aplican en el orden dado, así que
    el último (el líder) prevalece en los campos que ambos corrigieron. Las discrepancias se devuelven en el resumen.
    Si una fila tiene un error, no escribe nada. Devuelve un resumen."""
    from common import chunk_index, file_sha256
    corpus = set(chunk_index())
    meta_all = json.loads((por_dir / REPARTO).read_text(encoding="utf-8"))
    data = {k: {r["id"]: r for r in read_jsonl(p)} for k, p in inputs.items()}
    errors, resumen = [], collections.defaultdict(collections.Counter)
    for hoja, destino in HOJAS_V2.items():
        master = review_dir / f"{hoja}.csv"
        meta = meta_all.get(hoja)
        if not meta:
            errors.append(f"{REPARTO} no tiene el reparto de {hoja}")
            continue
        if file_sha256(master) != meta["sha256_maestra"]:
            errors.append(f"{master.name} cambió después de dividirla: los archivos por revisor no corresponden")
        for nombre in revisores:
            items = {it["id"]: it["rol"] for it in meta["asignacion"].get(nombre, [])}
            fp = por_dir / f"{hoja}_{nombre}.csv"
            if not items:
                continue
            if not fp.exists():
                errors.append(f"falta {fp.name}")
                continue
            _, frows = _read_sheet(fp)
            ids = [d.get("id", "") for d in frows]
            if sorted(ids) != sorted(items):
                errors.append(f"{fp.name}: las filas no coinciden con el reparto ({len(ids)} vs {len(items)})")
                continue
            for d in frows:
                rid, rol = d["id"], items[d["id"]]
                r = data[destino].get(rid)
                if r is None:
                    errors.append(f"{rid}: no está en {inputs[destino]}")
                    continue
                n = "1" if rol == "revisor_1" else "2"
                is_test = hoja.startswith("revision_test")
                dec = ((d.get(f"decision_{n}") if is_test else (d.get("decision_final") or d.get("decision_1"))) or "").strip().lower()
                quien = (d.get(f"revisor_{n}") or "").strip()
                if not dec:
                    resumen[hoja]["sin_decision"] += 1
                    continue
                if dec not in DECISIONS:
                    errors.append(f"{rid}: decisión inválida «{dec}»")
                    continue
                if not quien:
                    errors.append(f"{rid}: decisión sin nombre en revisor_{n}")
                    continue
                d = {k: _remap_old_ids(v) if isinstance(v, str) else v for k, v in d.items()}
                new, e = parse_corrections(d, r, corpus)
                if dec == "approved" and new:
                    trial = dict(r, **new)
                    fails = step_check_failures(trial)
                    if fails:
                        e.append(f"la respuesta no pasa sus step_checks {fails}")
                if e:
                    errors.append(f"{rid} ({fp.name}): " + " | ".join(e))
                    continue
                entry = {"revisor": quien, "revisor_id": nombre, "archivo": fp.name, "rol": rol, "decision": dec,
                         "comentario": (d.get("comentario") or "").strip(), "campos_corregidos": sorted(new),
                         "aplicada": dec == "approved"}
                r["revisiones"] = [x for x in r.get("revisiones", []) if x.get("archivo") != fp.name] + [entry]
                if dec == "approved":
                    if "expected_response" in new and new["expected_response"] != r["expected_response"]:
                        r.setdefault("expected_response_original", r["expected_response"])
                    if any(r.get(k) != v for k, v in new.items()):
                        r.setdefault("correcciones_revision", [])
                        if sorted(new) not in r["correcciones_revision"]:
                            r["correcciones_revision"].append(sorted(new))
                    r.update(new)
                    r.pop("correcciones_propuestas", None)
                elif new:
                    r["correcciones_propuestas"] = {"revisor": quien, **new}
                aprobados = [x for x in r["revisiones"] if x["decision"] == "approved"]
                if is_test:
                    # el test exige dos revisores distintos con approved, o la decisión del líder ante una discrepancia
                    rid_ = lambda x: x.get("revisor_id") or x["revisor"]  # noqa: E731
                    otros = [x for x in r["revisiones"] if rid_(x) != lider]
                    if len({rid_(x) for x in aprobados}) >= 2:
                        r["review_status"] = "approved"
                        r.pop("resolucion_lider", None)
                    elif lider and any(rid_(x) == lider for x in aprobados) and any(x["decision"] != "approved" for x in otros):
                        r["review_status"] = "approved"
                        r["resolucion_lider"] = {"lider": lider, "motivo": "discrepancia entre revisores: decide el líder"}
                    else:
                        r["review_status"] = "in_review"
                else:
                    r["review_status"] = dec
                r["reviewer"] = " / ".join(dict.fromkeys(x["revisor"] for x in r["revisiones"])) or None
                r["review_comment"] = " | ".join(f"{x['revisor']}: {x['comentario']}" for x in r["revisiones"] if x["comentario"])
                r["n_revisores_aprobados"] = len({x["revisor"] for x in aprobados})
                resumen[hoja][f"{dec}{'_con_correcciones' if new else ''}"] += 1
    if errors:
        print("\n".join(errors))
        raise SystemExit(f"{len(errors)} errores: no se escribió nada.")
    discrepancias = []
    for k in data:
        for r in data[k].values():
            rv = [x for x in r.get("revisiones", []) if x.get("revisor_id") in revisores]
            if len({x["revisor_id"] for x in rv}) >= 2:
                decs = {x["revisor_id"]: (x["decision"], tuple(x["campos_corregidos"])) for x in rv}
                if len(set(decs.values())) > 1:
                    discrepancias.append({"id": r["id"], **{n: f"{d} {list(c) if c else ''}".strip() for n, (d, c) in decs.items()},
                                          "resuelto": "líder" if r.get("resolucion_lider") else r["review_status"]})
    if escribir:
        for k, p in inputs.items():
            write_jsonl(p, data[k].values())
    out = {h: dict(c) for h, c in resumen.items()}
    out["discrepancias"] = discrepancias
    return out


def report_combination(disc: list[dict], avisos: list[str], path: str | None = None) -> None:
    for x in avisos:
        print("aviso:", x)
    for x in disc:
        print("discrepancia:", json.dumps(x, ensure_ascii=False))
    print(f"{len(disc)} discrepancias entre revisores (sin resolver), {len(avisos)} avisos")
    if path and disc:
        keys = list(dict.fromkeys(k for x in disc for k in x))
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(disc)
        print(f"discrepancias -> {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export"); e.add_argument("--input", required=True); e.add_argument("--out", required=True)
    i = sub.add_parser("import"); i.add_argument("--input", required=True); i.add_argument("--csv", required=True); i.add_argument("--out", required=True)
    e2 = sub.add_parser("export-v2"); e2.add_argument("--input", required=True); e2.add_argument("--out", required=True)
    i2 = sub.add_parser("import-v2"); i2.add_argument("--input", required=True); i2.add_argument("--csv", required=True); i2.add_argument("--out", required=True)
    i2.add_argument("--por-revisor", default=None, metavar="DIR",
                    help="lee las decisiones de DIR/<hoja>_<nombre>.csv (y DIR/reparto.json) en vez de la hoja maestra --csv")
    i2.add_argument("--discrepancias", default=None, metavar="CSV", help="con --por-revisor: guarda las discrepancias en un CSV")
    s2 = sub.add_parser("split-v2", help="divide hojas maestras en un archivo por revisor")
    s2.add_argument("--csv", nargs="+", required=True); s2.add_argument("--out-dir", default="data/review/por_revisor")
    s2.add_argument("--forzar", action="store_true")
    ip = sub.add_parser("import-parcial", help="importa solo los archivos por revisor de las personas indicadas (12-12-2026)")
    ip.add_argument("--revisores", required=True, help="nombres separados por comas, p. ej. Jose")
    ip.add_argument("--por-revisor", default="data/review/por_revisor")
    ip.add_argument("--review-dir", default="data/review")
    ip.add_argument("--dataset", default="data/raw/dataset_v2.jsonl")
    ip.add_argument("--robustez", default="data/raw/robustez_v2.jsonl")
    ip.add_argument("--escribir", action="store_true", help="sin esta opción solo valida y resume (no escribe)")
    ip.add_argument("--lider", default=None, help="revisor que decide las discrepancias del test (aplicar su archivo al final)")
    a = ap.parse_args()
    if a.cmd == "import-parcial":
        res = import_parcial([x.strip() for x in a.revisores.split(",")], Path(a.por_revisor), Path(a.review_dir),
                             {"dataset": Path(a.dataset), "robustez": Path(a.robustez)}, a.escribir, a.lider)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        print("escrito" if a.escribir else "validación sin escribir (use --escribir)")
        raise SystemExit(0)
    if a.cmd == "split-v2":
        for m in a.csv:
            print(Path(m).name, split_por_revisor(Path(m), Path(a.out_dir), a.forzar))
        raise SystemExit(0)
    if a.cmd == "export":
        export(a)
    elif a.cmd == "import":
        import_(a)
    elif a.cmd == "export-v2":
        print(export_v2(read_jsonl(Path(a.input)), Path(a.out)), "filas ->", a.out)
    else:
        import_v2(a)
