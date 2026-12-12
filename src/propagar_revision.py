"""Propaga al resto del dataset los tipos de error que encontró la revisión humana (12-12-2026, revisión de José).

  python src/propagar_revision.py            # aplica las correcciones evidentes en data/raw/dataset_v2.jsonl y valida
  python src/propagar_revision.py --solo-validar

Se ejecuta DESPUÉS de `review.py import-parcial`. Solo contiene correcciones evidentes: el mismo error que el revisor
corrigió y aprobó en otra fila, con el mismo arreglo. Los casos dudosos no se tocan: están listados en
artifacts/evaluation/revision_jose/resumen.md. Cada registro tocado lleva `correccion_propagada` (motivo y fila de
origen) y conserva su respuesta anterior en `expected_response_original`. Idempotente.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, read_jsonl, write_jsonl  # noqa: E402

DATASET = ROOT / "data" / "raw" / "dataset_v2.jsonl"
ROBUSTEZ = ROOT / "data" / "raw" / "robustez_v2.jsonl"

# (id, motivo, fila de José que lo origina, reemplazos de texto [(viejo, nuevo)] o None, campos nuevos)
FIX = [
    ("V2-TR-b77-203", "afirmacion_sin_respaldo: G08-v1-007 dice que la tarjeta adicional «usa el saldo de la cuenta del "
     "titular», no que «se carga al saldo»", "V2-TR-b77-201/202 (approved)",
     [("cada una cuesta S/ 15 y se carga al saldo de su cuenta [G08-v1-007]",
       "cada una cuesta S/ 15 y utiliza el saldo de la cuenta del titular [G08-v1-007]")], {}),
    ("V2-TR-b77-205", "afirmacion_sin_respaldo: ídem", "V2-TR-b77-201/202 (approved)",
     [("cada una cuesta S/ 15 y se carga al saldo de su cuenta [G08-v1-007]",
       "cada una cuesta S/ 15 y utiliza el saldo de la cuenta del titular [G08-v1-007]")], {}),
    ("V2-TR-b77-026", "afirmacion_sin_respaldo: respondía «Sí» a recargas por intervalos; G13-v2-011 describe una recarga "
     "por saldo y no menciona intervalos", "V2-TR-b77-028 y V2-TE-b77-036 (approved)", None,
     {"expected_response": "La guía describe la recarga automática en Cuenta > Recarga automática: cuando su saldo baja del "
                           "monto que usted elige, se recarga un importe fijo desde una tarjeta de débito registrada. Puede "
                           "modificarla o desactivarla en cualquier momento [G13-v2-011]. La evidencia disponible no "
                           "especifica recargas por intervalos de tiempo. Consulte con un asesor para esa opción.",
      "expected_action": "derivar",
      "required_steps": ["Describir recarga automática por saldo", "Explicar que la evidencia no especifica intervalos temporales",
                         "Ofrecer asesor"]}),
    ("V2-VA-b77-017", "completa la corrección aprobada de José: 4 required_steps para 5 step_checks (el validador exige la "
     "misma longitud); se separa «aclarar que no hay evidencia sobre avisos» de «ofrecer asesor», como en sus step_checks",
     "V2-VA-b77-017 (approved)", None,
     {"required_steps": ["Sin comisión en soles o dólares", "Otras monedas: 2.5 %", "Recargos propios del comercio",
                         "Aclarar que no hay evidencia sobre avisos", "Ofrecer asesor"]}),
    ("V2-TE-ambiguedad-003-A","completa la corrección aprobada de José: su comentario dice «se elimina la pregunta "
     "redundante» y cambia la acción a orientar, pero la respuesta corregida conservaba la pregunta",
     "V2-TE-ambiguedad-003-A (approved, comentario)",
     [(" ¿Le falla con todo tipo de compra, incluidas las de internet?", "")], {}),
    ("V2-TE-ambiguedad-003-B", "ídem", "V2-TE-ambiguedad-003-B (approved, comentario)",
     [(" ¿Te falla en todo, también en compras por internet?", "")], {}),
]


def apply(recs: dict) -> list[str]:
    log = []
    for rid, motivo, origen, reps, campos in FIX:
        r = recs[rid]
        if r.get("correccion_propagada", {}).get("origen") == origen:
            log.append(f"{rid}: ya aplicada")
            continue
        new = dict(campos)
        if reps:
            t = r["expected_response"]
            for old, nw in reps:
                if old not in t:
                    raise SystemExit(f"{rid}: no se encontró el texto a reemplazar «{old}»")
                t = t.replace(old, nw)
            new["expected_response"] = t
        if new.get("expected_response", r["expected_response"]) != r["expected_response"]:
            r.setdefault("expected_response_original", r["expected_response"])
        r.update(new)
        r["correccion_propagada"] = {"motivo": motivo, "origen": origen, "campos": sorted(new), "fecha": "2026-12-12"}
        log.append(f"{rid}: {sorted(new)}")
    return log


def validate_all(recs: list[dict]) -> int:
    """Validador del dataset (finalize_dataset_v2.validate) + step_checks (review.step_check_failures)."""
    from finalize_dataset_v2 import validate
    from review import step_check_failures
    bad = 0
    for r in recs:
        e, _ = validate(r)
        e += [f"step_checks {f}" for f in step_check_failures(r)]
        if e:
            bad += 1
            print(f"ERROR {r['id']}: " + " | ".join(e))
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo-validar", action="store_true")
    a = ap.parse_args()
    rows = read_jsonl(DATASET)
    recs = {r["id"]: r for r in rows}
    if not a.solo_validar:
        print("\n".join(apply(recs)))
    allr = list(recs.values()) + read_jsonl(ROBUSTEZ)
    bad = validate_all(allr)
    print(f"validación: {len(allr)} registros, {bad} con errores")
    if bad:
        raise SystemExit("hay errores: no se escribió nada")
    if not a.solo_validar:
        write_jsonl(DATASET, rows)
        print(f"-> {DATASET}")


if __name__ == "__main__":
    main()
