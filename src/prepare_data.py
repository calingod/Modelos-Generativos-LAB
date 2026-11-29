"""Prepara las particiones de IntentAug a partir de data/raw/*.jsonl.

Pasos:
  1. Carga registros (borradores o revisados) y valida el esquema.
  2. Verifica que cada cita de la respuesta esté entre los fragmentos de contexto.
  3. Detecta duplicados de consulta (normalizada) y los excluye registrando el motivo.
  4. Asigna particiones POR scenario_group, estratificando por categoría. Un grupo
     completo (variantes formal/coloquial, paráfrasis, diálogos) cae en una sola partición.
     Si un registro ya trae `split` (p. ej. derivado del test de BANKING77), se respeta
     para todo su grupo.
  5. Escribe data/processed/{train,validation,test}.jsonl y data/manifest.json.

Ejemplos:
  python src/prepare_data.py                         # usa todo data/raw/*.jsonl
  python src/prepare_data.py --only-reviewed         # solo review_status == approved
  python src/prepare_data.py --tokenizer Qwen/Qwen2.5-1.5B-Instruct --revision 989aa79...  # longitudes en tokens
  python src/prepare_data.py --banking77-export      # descarga BANKING77-es y exporta candidatas

Exclusiones por defecto (28-11-2026), para que ningún conjunto de prueba entre al entrenamiento por accidente:
  - todo archivo dentro de data/archive/ (historial retirado), aunque el glob lo incluya;
  - todo registro con split == "test" cuyo source_dataset empiece con "banking77_test_independiente".
  Se registran en manifest["excluded"] / manifest["archivos_excluidos"]. Para incluirlos a propósito:
  --include-archive / --include-test-independiente.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import PROCESSED_DIR, ROOT, build_messages, chunk_index, cited_ids, file_sha256, read_jsonl, write_jsonl  # noqa: E402

REQUIRED = ["id", "scenario_group", "query", "contexts", "expected_response", "review_status", "expected_action", "language_variant"]
VALID_STATUS = {"draft", "in_review", "approved", "rejected"}
SPLIT_SEED = 2026  # semilla de partición (distinta de la semilla de entrenamiento, 42)
# «robustez» es un conjunto de evaluación aparte (casos de comportamiento): se escribe en su propio archivo y nunca en train.
SPLIT_NAMES = ("train", "validation", "test", "robustez")
ARCHIVE_DIR = ROOT / "data" / "archive"
INDEPENDENT_TEST_PREFIX = "banking77_test_independiente"


def is_archived(fp: Path, archive_dir: Path = ARCHIVE_DIR) -> bool:
    try:
        Path(fp).resolve().relative_to(Path(archive_dir).resolve())
        return True
    except ValueError:
        return False


def is_independent_test(r: dict) -> bool:
    return r.get("split") == "test" and str(r.get("source_dataset") or "").startswith(INDEPENDENT_TEST_PREFIX)


def select_sources(files: list[Path], include_archive: bool = False, include_independent_test: bool = False,
                   archive_dir: Path = ARCHIVE_DIR) -> tuple[list[dict], list[dict], list[str]]:
    """Lee los JSONL de entrada aplicando las exclusiones por defecto.

    Devuelve (registros, excluidos [{id, motivo}], archivos_excluidos)."""
    rows, excluded, skipped_files = [], [], []
    for fp in files:
        if not include_archive and is_archived(fp, archive_dir):
            skipped_files.append(str(fp))
            continue
        for r in read_jsonl(fp):
            if not include_independent_test and is_independent_test(r):
                excluded.append({"id": r.get("id"), "motivo": f"test independiente ({r.get('source_dataset')}), excluido por defecto"})
                continue
            r["_file"] = Path(fp).name
            rows.append(r)
    return rows, excluded, skipped_files


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return " ".join(re.sub(r"[^a-z0-9/ ]+", " ", s).split())


def validate(r: dict, corpus_ids: set) -> list[str]:
    errs = [f"falta {k}" for k in REQUIRED if k not in r]
    if errs:
        return errs
    if r["review_status"] not in VALID_STATUS:
        errs.append(f"review_status inválido: {r['review_status']}")
    ctx_ids = [c["chunk_id"] for c in r["contexts"]]
    for c in cited_ids(r["expected_response"]):
        if c not in ctx_ids:
            errs.append(f"cita {c} no está en contexts")
    for c in ctx_ids:
        if c not in corpus_ids:
            errs.append(f"chunk {c} no existe en el corpus")
    return errs


def assign_splits(groups: dict[str, list[dict]], ratios=(0.70, 0.15, 0.15), seed=SPLIT_SEED) -> dict[str, str]:
    rng = random.Random(seed)
    by_cat = collections.defaultdict(list)
    fixed = {}
    for g, rows in groups.items():
        pre = {r.get("split") for r in rows if r.get("split")}
        if len(pre) > 1:
            raise ValueError(f"grupo {g} con particiones contradictorias: {pre}")
        if pre:
            fixed[g] = pre.pop()
        else:
            by_cat[rows[0].get("category", "sin_categoria")].append(g)
    out = dict(fixed)
    for cat, gs in sorted(by_cat.items()):
        gs = sorted(gs)
        rng.shuffle(gs)
        n = len(gs)
        n_test = max(1, round(n * ratios[2])) if n >= 3 else 0
        n_val = max(1, round(n * ratios[1])) if n >= 3 else 0
        for i, g in enumerate(gs):
            out[g] = "test" if i < n_test else "validation" if i < n_test + n_val else "train"
    return out


# En c2d-usp/banking77-es-la el campo `rotulo` es texto traducido (no ClassLabel) con cientos de
# variantes de las 77 intenciones ("tarjeta_tragada", "tarjeta tragada.", "tarjeta_deglutida"...).
# Se mapea cada variante normalizada a la intención canónica de BANKING77 que cae dentro del
# alcance de la guía correspondiente. Excluidas a propósito (fuera del alcance de G01-G03):
# declined_cash_withdrawal (rechazado sin cargo), cash_withdrawal_not_recognised (fraude),
# cash_withdrawal_charge, exchange_rate, top-ups, cancel_transfer, declined/failed_transfer,
# transfer_fee, balance_not_updated_after_bank_transfer (abono entrante).
B77_MAP = [  # (categoria, intent_canonico, regex sobre el rótulo normalizado)
    ("tarjeta_retenida", "card_swallowed", r"\btarjeta\b.*\b(tragad|deglut|digerid|engull|retenid)|card swallowed"),
    ("retiro_sin_efectivo", "wrong_amount_of_cash_received",
     r"\b(monto|cantidad)\b.*\b(incorrect|errone)\w* .*(efectivo|dinero)|(efectivo|dinero) recibido incorrect|wrong amount of cash"),
    ("retiro_sin_efectivo", "pending_cash_withdrawal", r"^retir\w*\b.*\b(pendiente|espera|pending)\b|pending cash withdrawal"),
    ("transferencia_pendiente", "pending_transfer", r"^transferencia pendiente$|^pending transfer$"),
    ("transferencia_pendiente", "transfer_not_received_by_recipient", r"^transferencia no recibida|^transfiriendo no recibid|transfer not received"),
    ("transferencia_pendiente", "transfer_timing",
     r"^(tiempo|timming|temporalidad|temporizacion|momento|hora|horario|cronograma) de transferencia$|^transfer timing$"),
]


def b77_label_norm(s: str) -> str:
    return norm(s.replace("_", " "))


def b77_category(label: str) -> tuple[str, str] | None:
    ln = b77_label_norm(label)
    for cat, intent, rx in B77_MAP:
        if re.search(rx, ln):
            return cat, intent
    return None


def banking77_export(out_csv: Path):
    """Descarga BANKING77-es y exporta consultas candidatas para emparejar con guías.

    No crea ejemplos de entrenamiento: una consulta necesita contexto y respuesta revisada.
    Las derivadas del split test original deben marcarse split=test en sus registros.
    """
    from datasets import load_dataset
    ds = load_dataset("c2d-usp/banking77-es-la")
    print(ds)
    import csv
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    per_cat = collections.defaultdict(collections.Counter)
    variants = collections.defaultdict(collections.Counter)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_id", "split_origen", "rotulo", "frase", "categoria_sugerida", "intent_canonico"])
        for split, d in ds.items():
            feat = d.features.get("rotulo")
            names = getattr(feat, "names", None)
            labels_seen = collections.Counter()
            for i, row in enumerate(d):
                lab = row["rotulo"]
                lab_name = names[lab] if names and isinstance(lab, int) else str(lab)
                labels_seen[lab_name] += 1
                hit = b77_category(lab_name)
                if hit:
                    cat, intent = hit
                    w.writerow([f"banking77-es-la/{split}/{i}", split, lab_name, row["frase"], cat, intent])
                    per_cat[cat][(intent, split)] += 1
                    variants[intent][lab_name] += 1
                    n += 1
            print(f"[{split}] {len(d)} filas, {len(labels_seen)} variantes de rótulo")
    for cat in sorted(per_cat):
        print(f"\n## {cat}: {sum(per_cat[cat].values())} consultas")
        for intent in sorted({i for i, _ in per_cat[cat]}):
            tr, te = per_cat[cat][(intent, "train")], per_cat[cat][(intent, "test")]
            print(f"  {intent}: {tr + te} (train {tr}, test {te}) <- {len(variants[intent])} variantes: "
                  + ", ".join(f"{k!r}x{v}" for k, v in variants[intent].most_common()))
    print(f"\n{n} candidatas -> {out_csv}")


def main():
    ap = argparse.ArgumentParser()
    # Desde el 28-11-2026 solo los archivos v2 (dataset_v2.jsonl y robustez_v2.jsonl). El seed y el test v1 están en
    # data/archive/ y dataset_v2_seleccion.jsonl (sin respuestas) no coincide con el patrón.
    ap.add_argument("--raw-glob", default=str(ROOT / "data" / "raw" / "*_v2.jsonl"))
    ap.add_argument("--out-dir", default=str(PROCESSED_DIR))
    ap.add_argument("--only-reviewed", action="store_true", help="usar solo review_status == approved")
    ap.add_argument("--tokenizer", default=None, help="id o ruta del tokenizer para medir longitudes en tokens")
    ap.add_argument("--revision", default=None)
    ap.add_argument("--max-length", type=int, default=2048)
    ap.add_argument("--banking77-export", action="store_true")
    ap.add_argument("--include-archive", action="store_true", help="no excluir archivos dentro de data/archive/")
    ap.add_argument("--include-test-independiente", action="store_true",
                    help="no excluir registros split=test de source_dataset banking77_test_independiente*")
    args = ap.parse_args()

    if args.banking77_export:
        banking77_export(ROOT / "data" / "raw" / "banking77_candidatos.csv")
        return

    corpus = chunk_index()
    raw_files = sorted(Path().glob(args.raw_glob) if not Path(args.raw_glob).is_absolute()
                       else Path(args.raw_glob).parent.glob(Path(args.raw_glob).name))
    rows, excluded, skipped_files = select_sources(raw_files, args.include_archive, args.include_test_independiente)
    raw_files = [fp for fp in raw_files if str(fp) not in skipped_files]
    n_excluded_source = len(excluded)
    seen = {}
    kept = []
    for r in rows:
        errs = validate(r, set(corpus))
        if errs:
            excluded.append({"id": r.get("id"), "motivo": "; ".join(errs)})
            continue
        if args.only_reviewed and r["review_status"] != "approved":
            excluded.append({"id": r["id"], "motivo": f"no aprobado ({r['review_status']})"})
            continue
        if r["review_status"] == "rejected":
            excluded.append({"id": r["id"], "motivo": "rechazado en revisión"})
            continue
        key = norm(r["query"]) + "||" + json.dumps(r.get("history", []), ensure_ascii=False)
        if key in seen:
            excluded.append({"id": r["id"], "motivo": f"duplicado de {seen[key]}"})
            continue
        seen[key] = r["id"]
        kept.append(r)

    groups = collections.defaultdict(list)
    for r in kept:
        groups[r["scenario_group"]].append(r)
    split_of = assign_splits(groups)

    tok = None
    if args.tokenizer:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(args.tokenizer, revision=args.revision)

    splits = collections.defaultdict(list)
    lengths = collections.defaultdict(list)
    for r in kept:
        r = {k: v for k, v in r.items() if not k.startswith("_")}
        r["split"] = split_of[r["scenario_group"]]
        if tok is not None:
            text = tok.apply_chat_template(build_messages(r, include_target=True), tokenize=False)
            r["n_tokens"] = len(tok(text, add_special_tokens=False)["input_ids"])
            lengths[r["split"]].append(r["n_tokens"])
        else:
            lengths[r["split"]].append(len(r["expected_response"].split()))
        splits[r["split"]].append(r)

    out_dir = Path(args.out_dir)
    for name in SPLIT_NAMES:
        write_jsonl(out_dir / f"{name}.jsonl", sorted(splits[name], key=lambda x: x["id"]))

    def stats(xs):
        return {"n": len(xs), "min": min(xs), "max": max(xs), "mean": round(sum(xs) / len(xs), 1)} if xs else {"n": 0}

    row_splits = collections.defaultdict(set)
    for name, rs in splits.items():
        for r in rs:
            row_splits[r["scenario_group"]].add(name)
    leak = [g for g, ss in row_splits.items() if len(ss) > 1]
    manifest = {
        "created_at": dt.datetime.now().isoformat(timespec="seconds"),
        "split_seed": SPLIT_SEED,
        "only_reviewed": args.only_reviewed,
        "raw_files": {fp.name: file_sha256(fp) for fp in raw_files},
        "corpus_files": {p.name: file_sha256(p) for p in sorted((ROOT / "data" / "corpus").glob("*.md"))},
        "n_corpus_chunks": len(corpus),
        "n_raw": len(rows) + n_excluded_source,
        "archivos_excluidos": skipped_files,
        "n_kept": len(kept),
        "excluded": excluded,
        "groups_per_split": dict(collections.Counter(split_of.values())),
        "group_leakage": leak,
        "splits": {},
        "length_unit": "tokens" if tok is not None else "palabras_respuesta",
        "over_max_length": [r["id"] for s in splits.values() for r in s if r.get("n_tokens", 0) > args.max_length],
    }
    for name in SPLIT_NAMES:
        rs = splits[name]
        manifest["splits"][name] = {
            "n": len(rs),
            "file_sha256": file_sha256(out_dir / f"{name}.jsonl"),
            "por_categoria": dict(collections.Counter(r.get("category") for r in rs)),
            "por_variante": dict(collections.Counter(r["language_variant"] for r in rs)),
            "por_accion": dict(collections.Counter(r["expected_action"] for r in rs)),
            "por_review_status": dict(collections.Counter(r["review_status"] for r in rs)),
            "por_fuente": dict(collections.Counter(r.get("source_dataset") for r in rs)),
            "longitud": stats(lengths[name]),
        }
    (ROOT / "data" / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: {kk: v[kk] for kk in ("n", "por_review_status", "longitud")} for k, v in manifest["splits"].items()}, ensure_ascii=False, indent=1))
    print(f"excluidos: {len(excluded)} | fuga entre particiones: {len(leak)} -> data/manifest.json")


if __name__ == "__main__":
    main()
