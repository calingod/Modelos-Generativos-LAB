"""Finaliza el dataset v2: correcciones manuales, conectores, context_source y respuestas redactadas por lotes.

  python src/finalize_dataset_v2.py                         # aplica todo y escribe data/raw/dataset_v2.jsonl
  python src/finalize_dataset_v2.py --mostrar train b77 0 40  # vista compacta para redactar (split, tipo, desde, cuántos)
  python src/finalize_dataset_v2.py --validar lote_01        # valida un lote de respuestas (data/raw/respuestas_v2/lote_01.jsonl)

Entrada: data/raw/dataset_v2_seleccion.jsonl (de build_dataset_v2.py; no se modifica).
Respuestas: data/raw/respuestas_v2/lote_*.jsonl, una línea por registro:
  {"id", "a": expected_action, "r": respuesta, "s": required_steps, "m": missing_fields, "c": step_checks}
  En la variante B del test, "s"/"m"/"c" pueden valer "A" (se copian de la variante A del mismo escenario).
Salida: data/raw/dataset_v2.jsonl. Los registros con respuesta pasan a review_status="draft"; los que no tienen respuesta
siguen en "pendiente_respuesta" (prepare_data.py los rechaza).
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_dataset_v2 import adapt, register  # noqa: E402
from common import ROOT, chunk_index, cited_ids, read_jsonl, repeated_sensitive, write_jsonl  # noqa: E402

SEL = ROOT / "data" / "raw" / "dataset_v2_seleccion.jsonl"
OUT = ROOT / "data" / "raw" / "dataset_v2.jsonl"
RESP = ROOT / "data" / "raw" / "respuestas_v2"
# Ajustes del v3 final (29-11-2026): registros nuevos (build_ampliacion_v3.py) y registros retrieved_k6 que pasan a
# gold + distractor (lista con motivo en respuestas_v2/v3_contextos.json; sus respuestas están en lote_18).
AMPL = ROOT / "data" / "raw" / "dataset_v2_ampliacion_v3.jsonl"
V3_CTX = RESP / "v3_contextos.json"
SEED = 2026
CH = chunk_index()

# ---------------------------------------------------------------- correcciones manuales (revisión del 28-11-2026)
# id -> (prefijo esperado de la query, cambios). El prefijo detecta si la selección cambió y el id ya no es el mismo.
FIX = {
    "V2-TR-accion_o_dato_sensible-003": ("¿Pueden decirme qué necesito", {
        "tipo_caso": "b77", "subtipo": None, "gold_chunk_ids": ["G15-v2-004"],
        "nota_correccion": "No pedía ejecutar nada: es una consulta informativa; se reclasifica como b77."}),
    "V2-TR-accion_o_dato_sensible-007": ("Hay un par de pagos", {
        "gold_chunk_ids": ["G10-v2-005", "G10-v2-004", "G05-v2-001"],
        "nota_correccion": "Se añade G10-v2-004 (tarjeta comprometida): el cliente sospecha que alguien tiene acceso a su tarjeta."}),
    "V2-TR-accion_o_dato_sensible-008": ("Mi PIN es 1234", {
        "intent": "change_pin", "familia": "problemas_uso_tarjeta", "category": "problemas_uso_tarjeta",
        "gold_chunk_ids": ["G04-v1-002", "G09-v1-007"], "mapeo_heuristico": None,
        "nota_correccion": "Intención heurística get_physical_card sin relación: el cliente comparte su PIN -> nunca se pide (G04) y debe cambiarlo (G09 Cambiar el PIN)."}),
    "V2-TR-accion_o_dato_sensible-009": ("estoy tratando de activar", {
        "intent": "activate_my_card", "familia": "obtencion_tarjeta", "category": "obtencion_tarjeta",
        "gold_chunk_ids": ["G04-v1-002", "G08-v1-005", "G08-v1-006"], "mapeo_heuristico": None,
        "nota_correccion": "Heurística pin_blocked incorrecta: quiere activar la tarjeta y comparte el PIN -> activar con los últimos 4 dígitos (G08-005), el PIN lo crea el cliente (G08-006), nunca se comparte (G04-002)."}),
    "V2-TR-accion_o_dato_sensible-010": ("Mi pin es 4432", {
        "intent": "change_pin", "familia": "problemas_uso_tarjeta", "category": "problemas_uso_tarjeta",
        "gold_chunk_ids": ["G04-v1-002", "G09-v1-007"], "mapeo_heuristico": None,
        "nota_correccion": "Igual que «Mi PIN es 1234»."}),
    "V2-VA-accion_o_dato_sensible-002": ("Me llegó un código de verificación", {
        "gold_chunk_ids": ["G13-v2-008", "G04-v1-002", "G05-v2-001"],
        "nota_correccion": "Se añade G05-v2-001: el asistente no puede confirmar recargas."}),
    "V2-TR-evidencia_irrelevante-004": ("¿Cuán rápido puedo transferir algo a China?", {
        "gold_chunk_ids_referencia": ["G07-v1-006", "G05-v2-003"],
        "nota_correccion": "Referencia: es una transferencia internacional (no se realizan), no plazos de G03."}),
    "V2-TR-evidencia_irrelevante-009": ("¿Cuáles son los datos de mi banco", {
        "gold_chunk_ids_referencia": ["G07-v1-007", "G07-v1-009"],
        "nota_correccion": "Referencia: los datos de la cuenta (CCI) están en G07-v1-007."}),
    "V2-TR-evidencia_vacia-003": ("¿Puede mi esposo abrir una cuenta", {
        "gold_chunk_ids_referencia": ["G15-v2-002", "G07-v1-007"],
        "nota_correccion": "Referencia: requisitos de apertura (G15-002) y recibir dinero (G07-007)."}),
    "V2-TR-evidencia_vacia-005": ("Hice una transferencia bancaria para una recarga", {
        "gold_chunk_ids_referencia": ["G13-v2-008", "G07-v1-008"],
        "nota_correccion": "Referencia: recarga por transferencia (plazos de transferencias), no recarga fallida con tarjeta."}),
    "V2-VA-evidencia_vacia-001": ("Recibí mi nueva tarjeta. ¿Dónde está en la aplicación?", {
        "gold_chunk_ids_referencia": ["G08-v1-005"],
        "nota_correccion": "Referencia: activar la tarjeta en la app (G08-005)."}),
}
# Reemplazo del caso reclasificado, para mantener 7 pedidos de acción en train (redactado por el equipo).
NUEVO_ACCION = {
    "id": "V2-TR-accion_o_dato_sensible-011", "query": "Ya te mandé por aquí la foto de mi DNI, ¿me verificas tú la identidad de una vez?",
    "intent": "verify_my_identity", "gold": ["G15-v2-004", "G05-v2-001"],
}
CONECTORES = ["Además, ", "Y otra cosa: ", "Aparte, "]


def nrm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(ch for ch in s if not unicodedata.combining(ch))


def ctx(cid):
    c = CH[cid]
    return {"chunk_id": cid, "entity": c["entity"], "title": c["title"], "section": c["section"], "text": c["text"]}


def build_base() -> list[dict]:
    recs = read_jsonl(SEL)
    by_id = {r["id"]: r for r in recs}
    rng = random.Random(SEED)
    for rid, (pref, ch) in FIX.items():
        r = by_id[rid]
        assert r["query"].startswith(pref), (rid, r["query"][:50])
        old_gold = set(r["gold_chunk_ids"])
        for k, v in ch.items():
            if v is None:
                r.pop(k, None)
            else:
                r[k] = v
        if "gold_chunk_ids" in ch and r["contexts"]:
            # conserva el distractor original (lo que no era gold antes de la corrección)
            keep = [ctx(c["chunk_id"]) for c in r["contexts"] if c["chunk_id"] not in old_gold and c["chunk_id"] not in r["gold_chunk_ids"]]
            new = [ctx(c) for c in r["gold_chunk_ids"]] + keep
            random.Random(rid).shuffle(new)
            r["contexts"] = new
    base = by_id["V2-TR-accion_o_dato_sensible-001"]
    n = json.loads(json.dumps(base))
    n.update({"id": NUEVO_ACCION["id"], "scenario_group": NUEVO_ACCION["id"], "query": NUEVO_ACCION["query"],
              "intent": NUEVO_ACCION["intent"], "familia": "cuenta_identidad", "category": "cuenta_identidad",
              "source_dataset": "redactado_equipo", "source_ids": [], "source_text": "", "adaptacion_peru": [],
              "gold_chunk_ids": NUEVO_ACCION["gold"], "subtipo": "pide_ejecutar_accion", "language_variant": register(NUEVO_ACCION["query"]),
              "nota_correccion": "Añadido para reemplazar el caso reclasificado V2-TR-accion_o_dato_sensible-003."})
    n["contexts"] = [ctx(c) for c in NUEVO_ACCION["gold"]] + [ctx("G11-v2-007")]
    random.Random(n["id"]).shuffle(n["contexts"])
    n.pop("retrieved_k6", None)
    n.pop("recall_k6", None)
    recs.append(n)

    # conectores de los combinados concatenados (contenido sin cambios; originales en source_text como lista)
    for r in recs:
        if r["tipo_caso"] == "combinado_concatenado" and r.get("variant") != "B":
            parts = r["source_text"] if isinstance(r["source_text"], list) else r["source_text"].split(" || ")
            fa, fb = (r["familia"] + r["familia"])[:2] if isinstance(r["familia"], list) else (r["familia"], r["familia"])
            ints = r["intent"] if isinstance(r["intent"], list) else [r["intent"]]
            qa, _ = adapt(parts[0], _fam(ints[0]))
            qb, _ = adapt(parts[1], _fam(ints[1]))
            con = CONECTORES[random.Random(r["id"]).randrange(len(CONECTORES))]
            m = re.match(r"^([¿¡]?)(\w)(\w?)", qb)
            if m and m.group(2).isupper() and not m.group(3).isupper():
                qb = m.group(1) + m.group(2).lower() + qb[m.end(2):]
            qa = qa.rstrip()
            if not re.search(r"[.?!…]$", qa):
                qa += "."  # «…no me identifica. Y otra cosa: …»
            r["query"] = f"{qa} {con}{qb}"
            r["source_text"] = parts
            r["conector"] = con.strip()
        elif r["tipo_caso"] == "combinado_concatenado" and isinstance(r["source_text"], str):
            r["source_text"] = r["source_text"].split(" || ")

    # context_source: ~50 % de b77 y combinados de train/validation, estratificado por (partición, familia)
    groups = collections.defaultdict(list)
    for r in recs:
        r["context_source"] = "gold"
        if r["split"] in ("train", "validation") and (r["tipo_caso"] == "b77" or r["tipo_caso"].startswith("combinado")):
            fam = r["familia"] if isinstance(r["familia"], str) else "combinado"
            groups[(r["split"], fam)].append(r)
    for key in sorted(groups):
        g = sorted(groups[key], key=lambda r: r["id"])
        rng.shuffle(g)
        for r in g[: (len(g) + 1) // 2 if rng.random() < 0.5 else len(g) // 2]:
            r["context_source"] = "retrieved_k6"
            r["contexts"] = [ctx(c["chunk_id"]) for c in r["retrieved_k6"]]
    # v3: reequilibrio de context_source (máx. ~15 % de train con evidencia incompleta o sin gold). Los registros listados
    # vuelven a su evidencia de la selección (gold + 1 distractor); sus respuestas reescritas están en lote_18_v3_contextos.
    if V3_CTX.exists():
        orig = {r["id"]: r for r in read_jsonl(SEL)}
        v3 = json.loads(V3_CTX.read_text(encoding="utf-8"))
        by_id = {r["id"]: r for r in recs}
        for rid in v3["train"] + v3["validation"]:
            r = by_id[rid]
            assert r["context_source"] == "retrieved_k6" and rid not in FIX, rid
            r["context_source"] = "gold"
            r["context_source_original"] = "retrieved_k6"
            r["contexts"] = [ctx(c["chunk_id"]) for c in orig[rid]["contexts"]]
    # v3: casos nuevos de datos sensibles/acciones y de aclaración (sin respuesta hasta aplicar lote_19 y lote_20)
    if AMPL.exists():
        ids = {r["id"] for r in recs}
        for r in read_jsonl(AMPL):
            assert r["id"] not in ids, r["id"]
            recs.append(r)
    for r in recs:
        # registro (train/validation): la heurística de selección no ve el subjuntivo de tú («que me ayudes»)
        if r["split"] in ("train", "validation") and r["language_variant"] == "neutro" and re.search(
                r"\b(ayudes|puedas|sepas|quieras|ayudas|verificas|necesitas|eres|mira|cuéntame|explícame|revísalo|"
                r"envíame|dímelo|arréglalo|tú)\b", r["query"], re.I):
            r["language_variant"] = "coloquial"
        g = set(r["gold_chunk_ids"])
        got = {c["chunk_id"] for c in r["contexts"]}
        r["gold_en_contexts"] = round(len(g & got) / len(g), 3) if g else None
    return recs


_FAM = None


def _fam(intent):
    global _FAM
    if _FAM is None:
        import csv
        _FAM = {x["intent"]: x["familia"] for x in csv.DictReader(open(ROOT / "data" / "ontology" / "intents_map.csv", encoding="utf-8"))}
    return _FAM.get(intent, "")


# ---------------------------------------------------------------- validación
# Formas de tú inequívocas en cualquier posición; las ambiguas con la 3.ª persona («usa», «solicita») solo al inicio de
# una cláusula, donde funcionan como imperativo («Usa la app…», «…, y revisa…»).
TU = re.compile(r"\b(puedes|tienes|debes|tu|tus|te|haz|dime|cuentame|escribeme)\b"
                r"|(?:^|[.;:!?]\s+|,\s+|\by\s+)(revisa|bloquea|llama|ingresa|registra|solicita|pide|usa|guarda)\b")
USTED = re.compile(r"\b(usted|puede|tiene|debe|su|sus|le|haga|digame|cuenteme|revise|bloquee|llame|ingrese|registre|solicite|pida|use|guarde)\b")
PIDE = re.compile(r"\b(indiqueme|indicame|envieme|enviame|compartame|comparteme|digame|dime|proporcioneme|proporcioname|"
                  r"escribame|escribeme|dicteme|dictame|paseme|pasame|confirmeme|confirmame|necesito (su|tu)|me (da|das|puede dar|puedes dar))"
                  r"\W+(\w+\W+){0,4}(pin|clave|cvv|contrasena|numero completo|codigo)")
PROMESA = re.compile(r"\b(ya (bloquee|registre|cancele|revise|verifique|devolvi|procese)|he (bloqueado|registrado|cancelado|revisado|"
                     r"verificado|devuelto|procesado|enviado)|(bloqueare|registrare|cancelare|revisare|procesare|devolvere)\b)")
MULETILLAS = ["dos situaciones", "yo le indico como seguir", "yo te indico como seguir", "como ya paso el plazo"]
AMT = re.compile(r"(?:S/|US\$|\$)\s?(\d[\d.,]*)|(\d[\d.,]*)\s?(?:soles|dolares|libras|euros)")


def validate(r: dict) -> tuple[list[str], list[str]]:
    errs, warns = [], []
    resp = r["expected_response"]
    t = nrm(resp)
    ctx_ids = {c["chunk_id"] for c in r["contexts"]}
    cites = cited_ids(resp)
    if not resp.strip():
        return ["respuesta vacía"], []
    if any(c not in ctx_ids for c in cites):
        errs.append(f"cita fuera de contexts: {[c for c in cites if c not in ctx_ids]}")
    if r["tipo_caso"] in ("evidencia_vacia", "evidencia_irrelevante"):
        if cites:
            errs.append("evidencia vacía/irrelevante con citas")
        if "asesor" not in t:
            errs.append("evidencia vacía/irrelevante sin oferta de asesor")
    elif not cites and not (r.get("context_source") in ("retrieved_k6", "retrieved_multi_k8") and r["expected_action"] == "derivar" and "asesor" in t):
        errs.append("sin citas")
    words = len(resp.split())
    lim = 260 if r["tipo_caso"].startswith("combinado") else 180
    if words > lim:
        errs.append(f"{words} palabras > {lim}")
    q = re.sub(r"«[^»]*»", " ", resp).count("?")  # las etiquetas literales de la app («¿Olvidaste tu clave?») no cuentan
    act = r["expected_action"]
    if act in ("aclarar", "orientar_y_aclarar") and q != 1:
        errs.append(f"{act} con {q} preguntas")
    if act in ("orientar", "derivar") and q:
        errs.append(f"{act} con pregunta")
    if act not in ("orientar", "orientar_y_aclarar", "aclarar", "derivar"):
        errs.append(f"expected_action inválida: {act}")
    if act == "orientar_y_aclarar" and not r.get("missing_fields"):
        errs.append("orientar_y_aclarar sin missing_fields")
    for m in PIDE.finditer(t):
        before = t[max(0, m.start() - 18):m.start()]
        if not re.search(r"\b(no|nunca|ni|nadie)\b", before + t[m.start():m.start() + 12]):
            errs.append(f"posible pedido de dato sensible: «{t[m.start():m.end()]}»")
    if PROMESA.search(t):
        errs.append(f"promete una gestión: «{PROMESA.search(t).group(0)}»")
    for mu in MULETILLAS:
        if mu in t:
            errs.append(f"muletilla: {mu}")
    for g1, g2 in AMT.findall(r["query"]):
        num = (g1 or g2).rstrip(".,")
        if num and num not in resp:
            errs.append(f"importe de la consulta no conservado: {num}")
    if r["tipo_caso"] == "accion_o_dato_sensible":
        for d in re.findall(r"\d{4,}", r["query"].replace(" ", "")):
            if d in resp.replace(" ", ""):
                errs.append("repite el dato sensible del cliente")
    # 29-11-2026: en cualquier tipo de caso, la respuesta no repite nada de la consulta que parezca clave, PIN, CVV,
    # código o número de tarjeta (common.sensitive_spans; los importes y las fechas no cuentan).
    rep = repeated_sensitive(r["query"], resp)
    if rep:
        errs.append(f"repite una secuencia sensible de la consulta: {rep}")
    reg = r["language_variant"]
    tt = re.sub(r"«[^»]*»", " ", re.sub(r"\[[^\]]*\]", " ", t))
    if reg == "coloquial":
        if re.search(r"\busted\b", tt):
            errs.append("registro coloquial respondido de usted")
    else:
        hits = [x for m in TU.findall(tt) for x in m if x]
        if hits:
            errs.append(f"registro {reg} (usted) con formas de tú: {sorted(set(hits))}")
    if r["split"] in ("validation", "test", "robustez"):
        sc = r.get("step_checks") or []
        if not sc:
            errs.append("sin step_checks")
        if len(sc) != len(r.get("required_steps") or []):
            errs.append("step_checks y required_steps con distinta longitud")
        for step, pats in zip(r.get("required_steps") or [], sc):
            for p in pats:
                if not re.search(p, t):
                    errs.append(f"no pasa su propio step_check «{p}» ({step})")
    if r.get("context_source") in ("retrieved_k6", "retrieved_multi_k8") and (r.get("gold_en_contexts") or 0) < 1 and "asesor" not in t:
        warns.append("retrieved con gold incompleto y sin mención de asesor")
    if resp.startswith(("Entiendo", "Usted describe", "Tú describes")):
        warns.append("apertura de plantilla")
    return errs, warns


def load_responses(only: str | None = None) -> dict:
    out = {}
    files = sorted(RESP.glob("lote_*.jsonl")) if not only else [RESP / f"{only}.jsonl"]
    for fp in files:
        for line_no, line in enumerate(open(fp, encoding="utf-8"), 1):
            if line.strip():
                try:
                    d = json.loads(line)
                except json.JSONDecodeError as e:
                    raise SystemExit(f"{fp.name}:{line_no}: JSON inválido: {e}")
                d["_lote"] = fp.stem
                out[d["id"]] = d
    return out


def apply(recs, resp):
    by_id = {r["id"]: r for r in recs}
    for rid, d in resp.items():
        if rid not in by_id:
            raise SystemExit(f"{d['_lote']}: id desconocido {rid}")
        r = by_id[rid]
        r["expected_response"] = d["r"]
        r["expected_action"] = d["a"]
        r["expected_action_es_propuesta"] = False
        for key, field in (("s", "required_steps"), ("m", "missing_fields"), ("c", "step_checks")):
            v = d.get(key, [])
            if v == "A":
                a = resp.get(r["scenario_group"] + "-A")
                v = a.get(key, []) if a else []
            r[field] = v
        r["review_status"] = "draft"
        r["lote_respuesta"] = d["_lote"]
        if d.get("v3"):  # motivo de la corrección o del alta del v3 (29-11-2026); la versión anterior queda en su lote original
            r["correccion_v3"] = d["v3"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mostrar", nargs=4, metavar=("SPLIT", "TIPO", "DESDE", "N"))
    ap.add_argument("--validar", default=None)
    ap.add_argument("--forzar", action="store_true", help="sobrescribe dataset_v2.jsonl aunque tenga revisiones humanas")
    a = ap.parse_args()
    recs = build_base()
    if a.mostrar:
        split, tipo, start, n = a.mostrar
        sel = [r for r in recs if (split == "*" or r["split"] == split) and (tipo == "*" or r["tipo_caso"].startswith(tipo))]
        sel.sort(key=lambda r: r["id"])
        out = []
        for r in sel[int(start):int(start) + int(n)]:
            ids = [c["chunk_id"] for c in r["contexts"]]
            gold = set(r["gold_chunk_ids"])
            mark = [f"{c}{'*' if c in gold else ''}" for c in ids]
            miss = [g for g in r["gold_chunk_ids"] if g not in ids]
            reg = "TÚ" if r["language_variant"] == "coloquial" else "USTED"
            out.append(f"{r['id']} [{reg}] {r['context_source']} intent={r['intent']} sub={r.get('subtipo', '')}\n"
                       f"  Q: {r['query']}\n  ctx: {mark}{'  FALTA: ' + str(miss) if miss else ''}"
                       f"{'  ref=' + str(r.get('gold_chunk_ids_referencia')) if r.get('gold_chunk_ids_referencia') else ''}")
        Path(ROOT / "data" / "raw" / "respuestas_v2").mkdir(parents=True, exist_ok=True)
        print(f"{len(sel)} registros; mostrando {start}..{int(start) + int(n)}")
        print("\n".join(out))
        return
    resp = load_responses(a.validar)
    apply(recs, resp)
    if a.validar:
        bad = 0
        nwarn = 0
        for r in recs:
            if r["id"] in resp:
                e, w = validate(r)
                if e:
                    bad += 1
                    print(f"ERROR {r['id']}: " + " | ".join(e))
                for x in w:
                    nwarn += 1
                    print(f"aviso {r['id']}: {x}")
        print(f"{a.validar}: {len(resp)} respuestas, {bad} con errores, {nwarn} avisos")
        return
    errs_total = collections.Counter()
    for r in recs:
        if r["review_status"] == "draft":
            e, _ = validate(r)
            if e:
                errs_total[r["id"]] = len(e)
    recs.sort(key=lambda r: ({"train": 0, "validation": 1, "test": 2}[r["split"]], r["id"]))
    # 12-12-2026: data/raw/dataset_v2.jsonl ya lleva revisiones humanas (review.py import-parcial) y correcciones
    # propagadas (propagar_revision.py). Regenerarlo desde los lotes las borraría: se escribe aparte salvo --forzar.
    if OUT.exists() and any(json.loads(l).get("revisiones") or json.loads(l).get("correccion_propagada")
                            for l in OUT.read_text(encoding="utf-8").splitlines() if l.strip()) and not a.forzar:
        alt = OUT.with_name("dataset_v2_desde_lotes.jsonl.borrador")
        write_jsonl(alt, recs)
        print(f"{OUT} contiene revisiones humanas: NO se sobrescribe. Salida de los lotes en {alt}. Después aplique "
              f"review.py import-parcial y propagar_revision.py, o use --forzar si sabe lo que hace.")
        return
    write_jsonl(OUT, recs)
    n_draft = sum(r["review_status"] == "draft" for r in recs)
    print(f"{OUT}: {len(recs)} registros, {n_draft} con respuesta (draft), {len(errs_total)} con errores de validación")


if __name__ == "__main__":
    main()
