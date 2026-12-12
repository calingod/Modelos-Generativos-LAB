"""Pasos de datos del prompt 10B-hoy (12-12-2026). Cada paso es idempotente y deja rastro en el registro.

  python src/aplicar_10b.py contextos-test   # fragmentos que citan las correcciones de Marlon (antes de importar)
  python src/aplicar_10b.py dudosos          # dudosos del 10A según DECISIONES (aclarar, internacionales, canales)
  python src/aplicar_10b.py remap            # chunk_id a la versión nueva de las guías + texto de los contexts
  python src/aplicar_10b.py reescribir       # respuestas afectadas por los cambios de las guías (lista FIX_GUIAS)
  python src/aplicar_10b.py contextos-k8     # train/validation retrieved: multi k=8 + anclas (paso 2b)

Borradores anteriores: data/archive/raw/pre_10b/.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import chunk_index, cited_ids, read_jsonl, write_jsonl  # noqa: E402

DATASET = ROOT / "data" / "raw" / "dataset_v2.jsonl"
ROBUSTEZ = ROOT / "data" / "raw" / "robustez_v2.jsonl"

# Fragmentos que citan las respuestas corregidas de Marlon (ids de la versión vigente al importar; `remap` los actualiza).
CONTEXTOS_TEST = {
    "V2-TE-b77-015": ["G06-v2-004"],
    "V2-TE-b77-016": ["G14-v2-002", "G11-v2-007"],
    "V2-TE-combinado_concatenado-003": ["G07-v1-008"],
    "V2-TE-fuera_cobertura-001": ["G05-v2-001", "G04-v1-003"],
    "V2-TE-fuera_cobertura-003": ["G15-v2-002", "G04-v1-003"],
    "V2-TE-fuera_cobertura-005": ["G07-v1-006"],
}


def ctx(c: dict) -> dict:
    return {k: c[k] for k in ("chunk_id", "entity", "title", "section", "text")}


def load() -> tuple[list[dict], list[dict]]:
    return read_jsonl(DATASET), read_jsonl(ROBUSTEZ)


def save(ds: list[dict], rb: list[dict]) -> None:
    write_jsonl(DATASET, ds)
    write_jsonl(ROBUSTEZ, rb)


def contextos_test() -> None:
    idx = chunk_index()
    ds, rb = load()
    n = 0
    for r in ds:
        base = re.sub(r"-[AB]$", "", r["id"])
        add = CONTEXTOS_TEST.get(base)
        if not add:
            continue
        have = {c["chunk_id"] for c in r["contexts"]}
        for cid in add:
            if cid not in have:
                r["contexts"].append(ctx(idx[cid]))
                r.setdefault("contextos_agregados_10b", []).append(cid)
                n += 1
    save(ds, rb)
    print(f"contextos agregados: {n}")


DUDOSOS_ACLARAR = ["V2-TR-fuera_cobertura-018"] + [f"V3-TR-aclaracion-{i:03d}" for i in
                    (1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 22, 24, 25)] + \
                  [f"V3-VA-aclaracion-{i:03d}" for i in (2, 3, 4, 5)]

# Transferencias con el extranjero: FinAndes Demo no realiza ni recibe transferencias con el extranjero (G07), sin plazos.
_ASESOR_F = "un asesor puede atenderle en la Línea de Atención 24 horas o en el chat de la app [G04-v1-003]."
INTERNACIONALES = {
    "V2-TR-b77-033": (["G07-v1-007", "G04-v1-003"], ["G07-v1-007"],
        "FinAndes Demo no recibe transferencias desde el extranjero [G07-v1-007], así que un envío desde Francia no puede "
        "abonarse en su cuenta. Consulte el estado del envío con la entidad desde la que lo hizo; si necesita más "
        "orientación, " + _ASESOR_F),
    "V2-TR-b77-247": (["G07-v1-006", "G04-v1-003"], ["G07-v1-006"],
        "FinAndes Demo no realiza transferencias al extranjero [G07-v1-006], así que no puedo indicarle plazos para un envío "
        "a otro país. Si en la app figura una transferencia pendiente a otro país, " + _ASESOR_F),
    "V2-TR-b77-338": (["G07-v1-007", "G04-v1-003"], ["G07-v1-007"],
        "FinAndes Demo no recibe transferencias desde el extranjero [G07-v1-007], así que un envío desde Estados Unidos no "
        "puede abonarse en su cuenta y no hay un plazo de espera que indicarle. Si necesita más orientación, " + _ASESOR_F),
    "V2-TR-b77-340": (["G07-v1-007", "G04-v1-003"], ["G07-v1-007"],
        "FinAndes Demo no recibe transferencias desde el extranjero [G07-v1-007], así que un envío desde Estados Unidos no "
        "puede abonarse en su cuenta. Consulte el estado del envío con la entidad desde la que lo hizo; si necesita más "
        "orientación, " + _ASESOR_F),
}

_LINEA = re.compile(r"L[ií]nea de Atenci[oó]n", re.I)
_CHAT = re.compile(r"\bchat\b", re.I)
_MENCION = re.compile(r" (?:en|por) la L[ií]nea de Atenci[oó]n 24 horas(?: o (?:en|por) el chat de la app)?")


def _canal_sin_respaldo(r: dict) -> bool:
    t, ctxt = r["expected_response"], " ".join(c["text"] for c in r["contexts"])
    return any(p.search(t) and not p.search(ctxt) for p in (_LINEA, _CHAT))


def _citar_tras_mencion(t: str, cid: str) -> str:
    """Añade [cid] al final de la primera oración que menciona la Línea o el chat (antes del punto final)."""
    m = re.search(r"(L[ií]nea de Atenci[oó]n|\bchat\b)", t, re.I)
    end = re.search(r"(?<!S/)(?<!US\$)[.;?](?=\s|$)", t[m.end():])
    pos = m.end() + end.start() if end else len(t)
    return t[:pos].rstrip() + f" [{cid}]" + t[pos:]


def _registro(r: dict, motivo: str, campos: list[str]) -> None:
    r.setdefault("correccion_10b", [])
    if not any(x["motivo"] == motivo for x in r["correccion_10b"]):
        r["correccion_10b"].append({"motivo": motivo, "campos": campos, "fecha": "2026-12-12"})


# Correcciones importadas con distinto número de required_steps que de step_checks: se separan los pasos como en los
# step_checks del revisor (sin tocar el texto). VA-b77-017: la reimportación de José volvió a dejar 4 pasos.
LONGITUDES = {
    "V2-VA-b77-017": ["Sin comisión en soles o dólares", "Otras monedas: 2.5 %", "Recargos propios del comercio",
                      "Aclarar que no hay evidencia sobre avisos", "Ofrecer asesor"],
    "V2-TE-b77-016-A": ["Solo soles y dólares: ese cambio no se hace en la app", "Pago con tarjeta: tasa de la red",
                        "Comisión de 2.5 %", "Reclamo y plazo"],
    "V2-TE-b77-016-B": ["Solo soles y dólares: ese cambio no se hace en la app", "Pago con tarjeta: tasa de la red",
                        "Comisión de 2.5 %", "Reclamo y plazo"],
}


def dudosos() -> None:
    from finalize_dataset_v2 import validate
    from review import step_check_failures
    idx = chunk_index()
    ds, rb = load()
    n = {"aclarar": 0, "internacional": 0, "canal_cita": 0, "canal_quitado": 0}
    for r in ds + rb:
        if r["id"] in LONGITUDES and len(r["required_steps"]) != len(r["step_checks"]):
            r["required_steps"] = LONGITUDES[r["id"]]
            _registro(r, "required_steps separados para coincidir con los step_checks del revisor", ["required_steps"])
        if r["id"] in DUDOSOS_ACLARAR and r["expected_action"] == "aclarar":
            r["expected_action"] = "orientar_y_aclarar"
            _registro(r, "aclarar que también orienta → orientar_y_aclarar (DECISIONES 10B)", ["expected_action"])
            n["aclarar"] += 1
        if r["id"] in INTERNACIONALES and not any("extranjero" in x["motivo"] for x in r.get("correccion_10b", [])):
            add, gold, text = INTERNACIONALES[r["id"]]
            r.setdefault("expected_response_original", r["expected_response"])
            r["contexts"] += [ctx(idx[c]) for c in add if c not in {x["chunk_id"] for x in r["contexts"]}]
            r["gold_chunk_ids"], r["expected_response"] = gold, text
            r["required_steps"] = ["FinAndes Demo no hace transferencias con el extranjero", "Asesor"]
            r["step_checks"] = [r"extranjero", r"asesor"]
            _registro(r, "transferencia con el extranjero: sin plazos nacionales (DECISIONES 10B, G07)",
                      ["contexts", "gold_chunk_ids", "expected_response", "required_steps", "step_checks"])
            n["internacional"] += 1
        if _canal_sin_respaldo(r):
            r.setdefault("expected_response_original", r["expected_response"])
            if r["tipo_caso"] in ("evidencia_vacia", "evidencia_irrelevante"):
                r["expected_response"] = _MENCION.sub("", r["expected_response"])
                _registro(r, "canal sin respaldo en un caso de evidencia vacía o irrelevante: se quita la mención", ["expected_response"])
                n["canal_quitado"] += 1
            else:
                if "G04-v1-003" not in {x["chunk_id"] for x in r["contexts"]}:
                    r["contexts"].append(ctx(idx["G04-v1-003"]))
                r["expected_response"] = _citar_tras_mencion(r["expected_response"], "G04-v1-003")
                _registro(r, "canal sin respaldo: se agrega G04-v1-003 a contexts y se cita", ["contexts", "expected_response"])
                n["canal_cita"] += 1
    errs = []
    for r in ds + rb:
        e, _ = validate(r)
        e += [f"step_check {x}" for x in step_check_failures(r)]
        if _canal_sin_respaldo(r):
            e.append("canal aún sin respaldo")
        if e:
            errs.append(f"{r['id']}: {e}")
    print(n)
    if errs:
        print("\n".join(errs[:40]))
        raise SystemExit(f"{len(errs)} errores: no se escribió nada")
    save(ds, rb)
    print("escrito")


REMAP = ROOT / "data" / "corpus" / "revision_guias" / "remap_10b.json"
_ID = re.compile(r"\bG\d{2}-v\d+-\d{3}[a-z]?\b")
NO_REMAP = {"expected_response_original", "revisiones", "correccion_propagada", "retrieved_k6"}  # historial: se conserva


def _sub_ids(x, m: dict):
    if isinstance(x, str):
        return _ID.sub(lambda g: m.get(g.group(0), g.group(0)), x)
    if isinstance(x, list):
        return [_sub_ids(v, m) for v in x]
    if isinstance(x, dict):
        return {k: (v if k in NO_REMAP else _sub_ids(v, m)) for k, v in x.items()}
    return x


def remap() -> None:
    """chunk_id de las guías versionadas -> versión nueva (mismo número de sección) y texto de los contexts del corpus nuevo."""
    import csv
    import shutil
    m = json.loads(REMAP.read_text(encoding="utf-8"))
    idx = chunk_index()
    assert set(m.values()) <= set(idx), "el remap apunta a fragmentos que no existen"
    ds, rb = load()
    out, n = [], 0
    for rows in (ds, rb):
        new = []
        for r in rows:
            r2 = _sub_ids(r, m)
            r2["contexts"] = [ctx(idx[c["chunk_id"]]) for c in r2["contexts"]]
            n += r2 != r
            new.append(r2)
        out.append(new)
    bad = [(r["id"], c) for r in out[0] + out[1] for c in [x["chunk_id"] for x in r["contexts"]] + r["gold_chunk_ids"]
           + cited_ids(r["expected_response"]) if c not in idx]
    assert not bad, bad[:10]
    save(*out)
    # mapa de intenciones y casos de control (copia previa en el archivo)
    arch = ROOT / "data" / "archive" / "pre_10b"
    arch.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "data" / "ontology" / "intents_map.csv", ROOT / "data" / "control" / "casos_demo.jsonl"):
        if not (arch / f.name).exists():
            shutil.copy2(f, arch / f.name)
        f.write_text(_sub_ids(f.read_text(encoding="utf-8"), m), encoding="utf-8")
    left = [i for f in (ROOT / "data" / "ontology" / "intents_map.csv", ROOT / "data" / "control" / "casos_demo.jsonl")
            for i in _ID.findall(f.read_text(encoding="utf-8")) if i not in idx]
    assert not left, left
    print(f"registros remapeados: {n}; intents_map y casos_demo actualizados (copia en {arch.relative_to(ROOT)})")


_CARGO_F = ("puede reclamar en Ayuda > Reclamos > Cargo con tarjeta; si es un cargo que no reconoce, trátelo como operación no "
            "reconocida: bloquee la tarjeta y reclame en Ayuda > Reclamos > Operación no reconocida [G11-v3-008].")
# Respuestas afectadas por los cambios de las guías (detectadas por chunk_id y por el dato que cambió): (id, antes, después).
FIX_GUIAS = [
    ("V2-TR-b77-098", "si pertenece a FinAndes Demo o a otra red", "si es de la red aliada de FinAndes Demo o de otra red"),  # D10
    ("V2-VA-combinado_concatenado-006", "aunque el cajero sea de FinAndes Demo; solicite una de reposición en la app o en una "
     "agencia, que llega en", "aunque el cajero sea de la red aliada de FinAndes Demo; solicite una de reposición en la app o "
     "en una agencia, que no tiene costo y llega en"),  # D10, D6
    ("V2-TR-b77-223", "La primera tarjeta física no tiene costo.", "La tarjeta física no tiene costo; solo cada tarjeta "
     "adicional cuesta S/ 15."),  # D6
    ("V2-TR-b77-086", "si no se revierte o es otro cargo que no reconoce, puede reclamar en Ayuda > Reclamos > Cargo con "
     "tarjeta [G11-v3-008].", "si no se revierte, " + _CARGO_F),  # G11-v3-008 (coherente con G10)
    ("V2-TR-b77-178", "Si no se revierte, o si es otro cargo extra que no reconoce, puede reclamar en Ayuda > Reclamos > Cargo "
     "con tarjeta [G11-v3-008].", "Si no se revierte, " + _CARGO_F),
    ("V2-VA-b77-036", "Si no se revierte, o si es otro cargo que no reconoce, puede reclamar en Ayuda > Reclamos > Cargo con "
     "tarjeta [G11-v3-008].", "Si no se revierte, " + _CARGO_F),
    ("V2-TR-b77-209", "Las guías que tengo no indican que se puedan tener varias tarjetas virtuales permanentes, así que para "
     "pedir 8 le sugiero consultar", "Cada cuenta tiene una sola tarjeta virtual permanente: si genera una nueva, la anterior "
     "se anula, así que no es posible tener 8 a la vez; las tarjetas de un solo uso son aparte y tienen sus propios límites "
     "[G12-v3-002]. Para más detalles, puede consultar"),  # D8
    ("V2-TR-b77-405", "Las recargas por transferencia siguen los plazos de las transferencias interbancarias [G13-v3-008].",
     "Las recargas por transferencia inmediata pueden tardar hasta una hora; las diferidas hechas en día hábil antes de las "
     "15:00 se abonan el mismo día, y las hechas a partir de las 15:00, en fin de semana o en feriado, el siguiente día "
     "hábil [G13-v3-008]."),  # D3, G13-v3-008
    ("V2-TE-b77-037-A", "Si recargó por transferencia, aplican los plazos de las transferencias interbancarias [G13-v3-008].",
     "Si recargó por transferencia, una inmediata puede tardar hasta una hora; una diferida hecha en día hábil antes de las "
     "15:00 se abona el mismo día, y una hecha a partir de las 15:00, en fin de semana o en feriado, el siguiente día hábil "
     "[G13-v3-008]."),
    ("V2-TE-b77-037-B", "Si fue por transferencia, se siguen los plazos de las transferencias interbancarias [G13-v3-008].",
     "Si fue por transferencia, una inmediata puede demorar hasta una hora; una diferida hecha en día hábil antes de las 15:00 "
     "llega el mismo día, y una hecha a partir de las 15:00, en fin de semana o en feriado, el siguiente día hábil "
     "[G13-v3-008]."),
    ("V2-TR-b77-365", "pertenece a una red internacional de pagos; puedes ver cuál es",
     "pertenece a una red internacional de pagos, Visa o Mastercard; puedes ver cuál es"),  # D9
]
# Reglas mecánicas (D4, D3, G14): (regex, reemplazo, condición sobre la respuesta)
REGLAS_GUIAS = [
    (r"\bes mayor de 18 años", "tiene 18 años o más", None),
    (r"\bser mayor de 18 años", "tener 18 años o más", None),
    (r"\bun familiar mayor de 18 años", "un familiar de 18 años o más", None),
    (r"\bpara mayores de 18 años", "para personas de 18 años o más", None),
    (r"\bfamiliares mayores de 18 años", "familiares de 18 años o más", None),
    (r"después de las 15:00", "a partir de las 15:00", None),
    (r"la tarifa por retiro en el extranjero", "la tarifa de S/ 15 por retiro en el extranjero", lambda t: "S/ 15" not in t),
    (r"la comisión por pagos en moneda extranjera", "una comisión de 2.5 % sobre el importe convertido si la moneda no es "
     "soles ni dólares", None),
]


def reescribir() -> None:
    from finalize_dataset_v2 import validate
    from review import step_check_failures
    ds, rb = load()
    by = {r["id"]: r for r in ds + rb}
    n_fix, n_reg = 0, collections.Counter()
    for rid, old, new in FIX_GUIAS:
        r = by[rid]
        if new in r["expected_response"]:
            continue
        assert r["expected_response"].count(old) == 1, (rid, old)
        r.setdefault("expected_response_original", r["expected_response"])
        r["expected_response"] = r["expected_response"].replace(old, new)
        _registro(r, "respuesta ajustada al cambio de guía (revisión 10B)", ["expected_response"])
        n_fix += 1
    for r in ds + rb:
        for pat, rep, cond in REGLAS_GUIAS:
            t = r["expected_response"]
            if re.search(pat, t) and (cond is None or cond(t)):
                r.setdefault("expected_response_original", t)
                r["expected_response"] = re.sub(pat, rep, t)
                _registro(r, f"regla de guía: «{pat}» → «{rep}» (revisión 10B)", ["expected_response"])
                n_reg[rep] += 1
    left = [r["id"] for r in ds + rb if re.search(r"mayor(es)? de 18|después de las 15|cajero sea de FinAndes|primera tarjeta "
                                                  r"física|comisión por pagos en moneda extranjera", r["expected_response"])]
    errs = [f"{r['id']}: {e}" for r in ds + rb for e in validate(r)[0] + [f"step {x}" for x in step_check_failures(r)]]
    print(f"correcciones puntuales: {n_fix}; reglas: {dict(n_reg)}; pendientes: {left}")
    if errs or left:
        print("\n".join(errs[:30]))
        raise SystemExit("no se escribió nada")
    save(ds, rb)
    print("escrito")


def contextos_k8(escribir: bool = False) -> None:
    """Paso 2b: los registros de train/validation con evidencia recuperada pasan de retrieved_k6 (dense, k=6) a la
    configuración actual (retrieval.RECOMENDADA: multi, k=8, anclas). Reglas:
    - contexts = los k recuperados, en su orden;
    - si la respuesta cita un fragmento que no quedó entre los k, se conserva (sustituye al último no citado): la respuesta
      no cambia y sigue usando solo lo que hay en contexts (`contexto_forzado`);
    - si la respuesta declara evidencia incompleta (gold_en_contexts < 1 antes) y ahora llegaría un gold que no cita, ese
      gold se reemplaza por el siguiente recuperado, para que la respuesta no contradiga su evidencia (`gold_retirado`);
    - tope: ≤ ~15 % de train con evidencia incompleta y ≤ 1536 tokens (prompt + respuesta)."""
    from retrieval import RECOMENDADA, Retriever
    idx = chunk_index()
    R = Retriever()
    ds, rb = load()
    k = RECOMENDADA["k"]
    stats = collections.Counter()
    for r in ds:
        if r["split"] not in ("train", "validation") or r.get("context_source") not in ("retrieved_k6", "retrieved_multi_k8"):
            continue
        res = R.search(r["query"], r.get("history"), k=k + 6, mode=RECOMENDADA["mode"],
                       history_policy=RECOMENDADA["history_policy"], anclas=RECOMENDADA["anclas"])
        ranked = [c["chunk_id"] for c in res]
        cited = list(dict.fromkeys(cited_ids(r["expected_response"])))
        gold = set(r.get("gold_chunk_ids") or [])
        incompleta_antes = (r.get("gold_en_contexts") if r.get("gold_en_contexts") is not None else 1) < 1
        prohibidos = (gold - set(cited)) if incompleta_antes else set()
        pool = [c for c in ranked if c not in prohibidos]
        new = pool[:k]
        forz = [c for c in cited if c not in new]
        for c in forz:  # sustituye al último no citado
            j = max(i for i, x in enumerate(new) if x not in cited)
            new[j] = c
        r["retrieved_multi_k8"] = ranked[:k]
        r["contexts"] = [ctx(idx[c]) for c in new]
        r["context_source"] = "retrieved_multi_k8"
        r["contexto_forzado"] = forz
        r["gold_retirado"] = sorted(prohibidos & set(ranked[:k]))
        r["gold_en_contexts"] = round(len(gold & set(new)) / len(gold), 3) if gold else None
        stats[r["split"]] += 1
        stats[f"{r['split']}_forzados"] += bool(forz)
        stats[f"{r['split']}_gold_retirado"] += bool(r["gold_retirado"])
    for sp in ("train", "validation"):
        rows = [r for r in ds if r["split"] == sp]
        inc = sum(1 for r in rows if r.get("gold_en_contexts") is not None and r["gold_en_contexts"] < 1)
        stats[f"{sp}_incompletos"] = f"{inc}/{len(rows)} = {inc / len(rows):.3f}"
    print(dict(stats))
    if escribir:
        save(ds, rb)
        print("escrito")


def recortar(max_length: int = 1536) -> None:
    """Si prompt + respuesta supera max_length (tokens de Qwen, plantilla renderizada), quita del final de contexts los
    fragmentos que la respuesta no cita y que no son gold, hasta que quepa (`contexts_recortados`)."""
    from transformers import AutoTokenizer
    from common import build_messages
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-1.5B-Instruct", revision="989aa7980e4cf806f80c7fef2b1adb7bc71aa306")

    def ntok(r):
        text = tok.apply_chat_template(build_messages(r, include_target=True), tokenize=False)
        return len(tok(text, add_special_tokens=False)["input_ids"])
    ds, rb = load()
    n, imposibles = 0, []
    for r in ds + rb:
        if r["split"] == "test" or ntok(r) <= max_length:
            continue
        keep = set(cited_ids(r["expected_response"])) | set(r.get("gold_chunk_ids") or [])
        quitados = []
        while ntok(r) > max_length:
            cand = [i for i, c in enumerate(r["contexts"]) if c["chunk_id"] not in keep]
            if not cand:
                imposibles.append(r["id"])
                break
            quitados.append(r["contexts"].pop(cand[-1])["chunk_id"])
        r["contexts_recortados"] = r.get("contexts_recortados", []) + quitados
        n += 1
    over = [(r["id"], ntok(r)) for r in ds + rb if r["split"] != "test" and ntok(r) > max_length]
    print(f"recortados: {n}; aún por encima de {max_length}: {over}; sin margen: {imposibles}")
    save(ds, rb)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("paso", choices=["contextos-test", "dudosos", "remap", "reescribir", "contextos-k8", "recortar"])
    ap.add_argument("--escribir", action="store_true", help="contextos-k8: sin esto solo mide")
    a = ap.parse_args()
    if a.paso == "contextos-k8":
        contextos_k8(a.escribir)
    else:
        {"contextos-test": contextos_test, "dudosos": dudosos, "remap": remap, "reescribir": reescribir,
         "recortar": recortar}[a.paso]()
