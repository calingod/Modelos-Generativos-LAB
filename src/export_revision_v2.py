"""Hojas de revisión v2 para el equipo (data/review/).

  python src/export_revision_v2.py
  python src/export_revision_v2.py --solo train,validation --v3   # v3 (29-11-2026): no toca ni lee test ni robustez

- revision_test_v2.csv: los 150 registros del test, agrupados por escenario (A y B juntos).
- revision_train_muestra_v2.csv: 100 de train, muestra estratificada por (tipo de caso, context_source, familia).
- revision_val_muestra_v2.csv: 30 de validation, misma estratificación.
- revision_robustez_v2.csv: los 20 casos de robustez.
Columnas e instrucciones: data/review/INSTRUCCIONES_REVISION.md. Se importan con `python src/review.py import-v2`.
"""
from __future__ import annotations

import argparse
import collections
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, read_jsonl  # noqa: E402
from review import export_v2  # noqa: E402

SEED = 2026
OUT = ROOT / "data" / "review"


def stratum(r):
    tipo = "combinado" if r["tipo_caso"].startswith("combinado") else r["tipo_caso"]
    fam = r["familia"] if isinstance(r["familia"], str) else ("varias" if r["familia"] else "-")
    return (tipo, r.get("context_source", "gold"), fam)


def stratified(rows, n, seed=SEED):
    """Asignación proporcional por estrato (mínimo 1 si cabe), resto por mayores residuos; orden reproducible."""
    rng = random.Random(seed)
    groups = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: r["id"]):
        groups[stratum(r)].append(r)
    total = len(rows)
    quota = {k: n * len(v) / total for k, v in groups.items()}
    alloc = {k: max(1, int(q)) if len(groups[k]) else 0 for k, q in quota.items()}
    while sum(alloc.values()) > n:  # demasiados mínimos: quitar de los estratos con más asignado
        k = max(alloc, key=lambda k: (alloc[k] - quota[k], alloc[k]))
        alloc[k] -= 1
    for k in sorted(quota, key=lambda k: -(quota[k] - int(quota[k]))):
        if sum(alloc.values()) >= n:
            break
        if alloc[k] < len(groups[k]):
            alloc[k] += 1
    out = []
    for k in sorted(groups):
        out += rng.sample(groups[k], min(alloc[k], len(groups[k])))
    return sorted(out, key=lambda r: (stratum(r), r["id"]))


def sample_v3(rows, n, previous_csv: Path | None):
    """Muestra del v3 (29-11-2026): todos los registros nuevos o reescritos (`correccion_v3`) + la muestra anterior (mismos ids,
    para no perder lo ya asignado) o, si no hay hoja anterior, una muestra estratificada de n registros sin cambios."""
    v3 = [r for r in rows if r.get("correccion_v3")]
    if previous_csv and previous_csv.exists():
        with open(previous_csv, encoding="utf-8-sig") as f:
            prev = {d["id"] for d in csv.DictReader(f)}
        base = [r for r in rows if r["id"] in prev and not r.get("correccion_v3")]
    else:
        base = stratified([r for r in rows if not r.get("correccion_v3")], n)
    return sorted(base + v3, key=lambda r: (stratum(r), r["id"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo", default="test,train,validation,robustez",
                    help="hojas a regenerar (lista separada por comas). Solo se leen las particiones de esas hojas")
    ap.add_argument("--v3", action="store_true",
                    help="train/validation: muestra anterior + todos los registros con correccion_v3, y columna correccion_v3")
    ap.add_argument("--muestra-previa-dir", default=str(ROOT / "data" / "archive" / "review" / "pre_v3"),
                    help="con --v3: carpeta con las hojas anteriores de train/validation (sus ids se conservan)")
    a = ap.parse_args()
    solo = [s.strip() for s in a.solo.split(",") if s.strip()]
    prev = Path(a.muestra_previa_dir)
    spec = {
        "test": ("revision_test_v2.csv", lambda rs: sorted(rs, key=lambda r: (r["scenario_group"], r.get("variant", "")))),
        "train": ("revision_train_muestra_v2.csv",
                  lambda rs: sample_v3(rs, 100, prev / "revision_train_muestra_v2.csv") if a.v3 else stratified(rs, 100)),
        "validation": ("revision_val_muestra_v2.csv",
                       lambda rs: sample_v3(rs, 30, prev / "revision_val_muestra_v2.csv") if a.v3 else stratified(rs, 30)),
        "robustez": ("revision_robustez_v2.csv", lambda rs: sorted(rs, key=lambda r: r["id"])),
    }
    for split in solo:
        name, select = spec[split]
        rows = select(read_jsonl(ROOT / "data" / "processed" / f"{split}.jsonl"))
        n = export_v2(rows, OUT / name, v3_col=a.v3 and split in ("train", "validation"))
        c = collections.Counter((stratum(r)[0], stratum(r)[1]) for r in rows)
        nv3 = sum(1 for r in rows if r.get("correccion_v3"))
        print(f"{name}: {n} filas ({nv3} nuevas o reescritas en el v3) | {dict(sorted(c.items()))}")


if __name__ == "__main__":
    main()
