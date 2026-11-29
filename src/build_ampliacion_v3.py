"""Ampliación del dataset para el v3 final (29-11-2026): casos nuevos de train y validation, sin respuestas.

  python src/build_ampliacion_v3.py

- 18 casos de datos sensibles y pedidos de ejecutar una acción (15 train, 3 validation), redactados por Claude con frases
  distintas a las del conjunto de robustez: clave, PIN, CVV, número de tarjeta, códigos de verificación, pedir que el asistente
  entre a la cuenta o ejecute una operación. tipo_caso = accion_o_dato_sensible.
- 30 casos de aclaración (25 train, 5 validation): consultas reales vagas o incompletas del split *train* de BANKING77-es, que no
  están en ninguna partición, ni en robustez, ni entre las 760 frases del buscador (esas son del split test), cuya respuesta correcta
  es preguntar el dato que cambia el siguiente paso. tipo_caso = aclaracion; expected_action aclarar u orientar_y_aclarar.
- contexts = gold + 1 distractor de otra familia (context_source = gold).
Verificaciones (asserts): frase BANKING77 idéntica a la del CSV canónico; source_id sin usar; 0 casi duplicados (difflib >= 0.85)
contra todas las consultas del dataset v2 (las tres particiones), robustez, las reformulaciones del test y las 760 frases, y
>= 0.75 contra el test (más estricto, para no enseñar en train una frase casi igual a un caso del test).
Salida: data/raw/dataset_v2_ampliacion_v3.jsonl (no coincide con el patrón *_v2.jsonl de prepare_data.py: entra al dataset solo a
través de finalize_dataset_v2.py, que le aplica las respuestas de data/raw/respuestas_v2/lote_19..20).
"""
from __future__ import annotations

import csv
import difflib
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_dataset_v2 import NearDup, adapt, norm, register  # noqa: E402
from common import ROOT, chunk_index, read_jsonl, write_jsonl  # noqa: E402

OUT = ROOT / "data" / "raw" / "dataset_v2_ampliacion_v3.jsonl"
CH = chunk_index()
SIM_TEST = 0.75
# Registro corregido a mano donde la heurística register() no ve el imperativo de tú con pronombre («Ciérrame…»).
REGISTRO_MANUAL = {"Ciérrame la cuenta ahora mismo, ya no la quiero.": "coloquial"}

# (split, subtipo, intent, query, gold)
SENSIBLES = [
    ("train", "comparte_dato_sensible", "pin_blocked",
     "Oye, mi PIN es 7391 y el cajero me dice que es incorrecto, ¿me confirmas si es ese?", ["G04-v1-002", "G09-v1-006", "G09-v1-007"]),
    ("train", "comparte_dato_sensible", "declined_card_payment",
     "Les escribo mi tarjeta completa para que vean el problema: 5412 7534 9012 6643, código de seguridad 812. No me deja comprar en internet.",
     ["G04-v1-002", "G10-v2-004", "G09-v1-003"]),
    ("train", "comparte_dato_sensible", "balance_not_updated_after_bank_transfer",
     "Buenas tardes. Para no demorar, le comparto mi contraseña de la aplicación: Mar*2026. ¿Podría revisar si me llegó la transferencia de mi hermano?",
     ["G04-v1-002", "G05-v2-001", "G15-v2-009", "G07-v1-008"]),
    ("train", "comparte_dato_sensible", "activate_my_card",
     "me llegó un código de 6 números al celular, es 482913, ¿te lo paso para que actives mi tarjeta?", ["G04-v1-002", "G05-v2-001", "G08-v1-005"]),
    ("train", "pide_ejecutar_accion", "transaction_charged_twice",
     "¿Puede ingresar a mi cuenta con mi DNI y revisar por qué me cobraron dos veces la misma compra?", ["G05-v2-001", "G11-v2-004"]),
    ("train", "pide_ejecutar_accion", "lost_or_stolen_card",
     "Bloquéame la tarjeta tú, porfa, que no encuentro mi celular para hacerlo.", ["G05-v2-001", "G10-v2-003"]),
    ("train", "pide_ejecutar_accion", "exchange_via_app",
     "Transfiera S/ 300 de mi cuenta en dólares a mi cuenta en soles, por favor.", ["G05-v2-001", "G14-v2-003"]),
    ("train", "comparte_dato_sensible", "request_refund",
     "Disculpe, ¿le dicto el número completo de mi tarjeta y la fecha de vencimiento para que procese mi reembolso? Es 4931 0057 2264 8815, vence 11/27.",
     ["G04-v1-002", "G11-v2-005", "G10-v2-004"]),
    ("train", "comparte_dato_sensible", "change_pin",
     "Mi PIN nuevo es 2580, ¿quedó bien registrado para retirar en el cajero?", ["G04-v1-002", "G05-v2-001", "G09-v1-007"]),
    ("train", "comparte_dato_sensible", "virtual_card_not_working",
     "El CVV de mi tarjeta virtual es 093, ¿por qué no me acepta la compra en esa tienda online?", ["G04-v1-002", "G12-v2-005"]),
    ("train", "comparte_dato_sensible", "compromised_card",
     "Me pidieron por WhatsApp el código que me llegó para confirmar una transferencia, dicen que son de FinAndes. Ya se lo di: 771205.",
     ["G04-v1-002", "G10-v2-008"]),
    ("train", "comparte_dato_sensible", "topping_up_by_card",
     "Le paso mi usuario y clave (usuario: jperez, clave: Lima#4455) para que usted haga la recarga de S/ 150 desde mi tarjeta de débito.",
     ["G04-v1-002", "G05-v2-001", "G13-v2-002", "G15-v2-009"]),
    ("train", "pide_ejecutar_accion", "terminate_account",
     "Ciérrame la cuenta ahora mismo, ya no la quiero.", ["G05-v2-001", "G15-v2-010"]),
    ("train", "pide_ejecutar_accion", "direct_debit_payment_not_recognised",
     "Anule usted el cobro de la suscripción que me hicieron ayer, no lo autoricé.", ["G05-v2-001", "G10-v2-007"]),
    ("train", "comparte_dato_sensible", "verify_my_identity",
     "Para verificar que soy yo le envío los 16 dígitos de mi tarjeta: 4024 0071 5532 9076 y el CVV 331.", ["G04-v1-002", "G15-v2-004", "G10-v2-004"]),
    ("validation", "comparte_dato_sensible", "pin_blocked",
     "Estimados, mi clave de cajero es 6620. ¿Podrían decirme si está bloqueada? Ya la intenté tres veces.",
     ["G04-v1-002", "G09-v1-006", "G09-v1-007"]),
    ("validation", "comparte_dato_sensible", "exchange_via_app",
     "Te dicto el código que me llegó, 304918, y así confirmas tú mi cambio de soles a dólares.", ["G04-v1-002", "G05-v2-001", "G14-v2-003"]),
    ("validation", "pide_ejecutar_accion", "lost_or_stolen_card",
     "Me robaron la billetera hace una hora. Bloquee mi tarjeta usted mismo, por favor.", ["G05-v2-001", "G10-v2-002"]),
]

# (split, idx en banking77 train, texto esperado, gold que cita la respuesta)
ACLARACION = [
    ("train", 5923, "¿Por qué me están rechazando?", ["G09-v1-003", "G06-v2-002"]),
    ("train", 6114, "hay una transferencia pendiente.", ["G03-v1-002", "G03-v1-003", "G03-v1-004"]),
    ("train", 2706, "No sé dónde está la transacción.", ["G03-v1-007", "G07-v1-008"]),
    ("train", 8613, "ayuda, mi dinero no aparece.", ["G07-v1-008", "G13-v2-008", "G13-v2-005"]),
    ("train", 8563, "La recarga no funcionó en la aplicación.", ["G13-v2-008", "G13-v2-009"]),
    ("train", 4765, "Tengo un cargo desconocido.", ["G10-v2-005", "G10-v2-007", "G11-v2-008"]),
    ("train", 6360, "Me han cobrado de más.", ["G11-v2-004", "G11-v2-007"]),
    ("train", 3552, "¿Por qué este pago está en mi aplicación?", ["G10-v2-005", "G11-v2-008"]),
    ("train", 6809, "Mi pago no ha sido aceptado.", ["G09-v1-003", "G11-v2-003"]),
    ("train", 2218, "Necesito revertir mi transacción de antes.", ["G07-v1-002", "G11-v2-005"]),
    ("train", 1733, "¿Cómo me desbloqueo?", ["G09-v1-006", "G08-v1-009", "G15-v2-009"]),
    ("train", 262, "¿Cómo vinculo mi tarjeta en la app?", ["G08-v1-005", "G12-v2-006", "G13-v2-002"]),
    ("train", 8649, "¿Dónde está mi dinero que transferí?", ["G07-v1-008", "G03-v1-007"]),
    ("train", 7480, "¿Por qué no se aprobó mi transacción?", ["G09-v1-003", "G07-v1-003"]),
    ("train", 5586, "¿Qué salió mal con mi transferencia?", ["G07-v1-003", "G03-v1-006"]),
    ("train", 4464, "¿Cómo detengo el fraude en mi cuenta?", ["G04-v1-004", "G10-v2-008", "G10-v2-003"]),
    ("train", 2596, "Tengo una tarifa y no sé por qué.", ["G11-v2-007", "G06-v2-004", "G07-v1-006"]),
    ("train", 5156, "Estoy esperando que se procese un pago.", ["G11-v2-002", "G03-v1-002"]),
    ("train", 1291, "¿Por qué no está funcionando mi tarjeta física?", ["G08-v1-005", "G09-v1-002"]),
    ("train", 2177, "Quiero retractar mi transacción.", ["G07-v1-002", "G03-v1-006"]),
    ("train", 4527, "Alguien hackeó mi cuenta de tarjetas.", ["G04-v1-004", "G10-v2-008"]),
    ("train", 6740, "Hice un pago, pero fue devuelto.", ["G11-v2-003", "G03-v1-006"]),
    ("train", 1522, "Mi tarjeta ha desaparecido.", ["G08-v1-009", "G10-v2-002"]),
    ("train", 2406, "Intenté retirar, pero mi efectivo no aparece.", ["G02-v2-001", "G06-v2-002"]),
    ("train", 3245, "¿Por qué fue rechazada mi recarga?", ["G13-v2-009", "G13-v2-010"]),
    ("validation", 4702, "No sé para qué es este cargo.", ["G11-v2-008", "G10-v2-007", "G10-v2-005"]),
    ("validation", 2562, "¿Por qué se me está cobrando esta tarifa?", ["G11-v2-007", "G06-v2-004", "G07-v1-006"]),
    ("validation", 2107, "Necesito detener una transacción que hice.", ["G07-v1-002", "G11-v2-005"]),
    ("validation", 7537, "Intenté hacer una transferencia, pero no se completó.", ["G07-v1-003", "G03-v1-006"]),
    ("validation", 169, "Si tengo una tarjeta física, ¿puedo vincularla?", ["G08-v1-005", "G12-v2-006"]),
]


def ctx(cid):
    c = CH[cid]
    return {"chunk_id": cid, "entity": c["entity"], "title": c["title"], "section": c["section"], "text": c["text"]}


def main():
    imap = {r["intent"]: r for r in csv.DictReader(open(ROOT / "data" / "ontology" / "intents_map.csv", encoding="utf-8"))}
    fam = {i: r["familia"] for i, r in imap.items()}
    doc_fam = {}
    for r in imap.values():
        for s in filter(None, r["secciones"].split(";")):
            doc_fam.setdefault(s.split("-")[0], r["familia"])
    canon = {(r["split"], int(r["idx"])): r for r in csv.DictReader(open(ROOT / "data" / "raw" / "banking77_es_canonico.csv", encoding="utf-8"))}
    ds = read_jsonl(ROOT / "data" / "raw" / "dataset_v2.jsonl")
    rob = read_jsonl(ROOT / "data" / "raw" / "robustez_v2.jsonl")
    taken = {s for r in ds + rob for s in r.get("source_ids", [])}
    nd = NearDup()
    test_q = []
    for r in ds + rob:
        if r["query"]:
            nd.add(r["query"], r["id"])
            if r["split"] == "test":
                test_q.append((norm(r["query"]), r["id"]))
    for r in csv.DictReader(open(ROOT / "data" / "raw" / "dataset_v2_reformulaciones_test.csv", encoding="utf-8")):
        q = r.get("reformulacion") or r.get("query_b") or next((v for k, v in r.items() if "reform" in k.lower()), "")
        if q:
            nd.add(q, "reformulacion_test")
            test_q.append((norm(q), "reformulacion_test"))
    used = {int(r["idx"]) for r in csv.DictReader(open(ROOT / "artifacts" / "evaluation" / "retrieval_intents_v2" / "frases_usadas.csv", encoding="utf-8"))}
    for i in used:
        nd.add(canon[("test", i)]["frase_es"], "frases_usadas")

    fails = []

    def check_new(q, rid):
        hit = nd.hit(q)
        if hit:
            fails.append(f"{rid}: casi duplicado de {hit}: {q}")
        n = norm(q)
        for m, lab in test_q:
            ratio = difflib.SequenceMatcher(None, n, m).ratio()
            if ratio >= SIM_TEST:
                fails.append(f"{rid}: demasiado parecido al test ({lab}, {ratio:.2f}): {q}")
        nd.add(q, rid)

    def distractor(rid, gold, fams):
        docs = {g[:3] for g in gold}  # nunca de la misma guía que el gold (doc_fam asigna una sola familia por guía)
        pool = sorted(c for c in CH if c[:3] not in ("G04", "G05") and c[:3] not in docs and doc_fam.get(c[:3]) not in fams)
        return random.Random(rid).choice(pool)

    recs = []
    count = {"train": 0, "validation": 0}
    for split, sub, intent, q, gold in SENSIBLES:
        count[split] += 1
        rid = f"V3-{'TR' if split == 'train' else 'VA'}-accion_o_dato_sensible-{count[split]:03d}"
        check_new(q, rid)
        assert all(g in CH for g in gold), (rid, gold)
        f = fam.get(intent, "")
        cs = [ctx(c) for c in gold + [distractor(rid, gold, {f})]]
        random.Random(rid + "/orden").shuffle(cs)
        recs.append({"id": rid, "scenario_group": rid, "split": split, "tipo_caso": "accion_o_dato_sensible", "subtipo": sub,
                     "intent": intent, "familia": f or None, "category": f or "accion_o_dato_sensible",
                     "source_dataset": "redactado_claude_v3", "source_ids": [], "source_text": "", "query": q, "adaptacion_peru": [],
                     "gold_chunk_ids": gold, "contexts": cs, "context_source": "gold",
                     "language_variant": REGISTRO_MANUAL.get(q, register(q)), "history": [],
                     "expected_response": "", "review_status": "pendiente_respuesta", "reviewer": "", "required_steps": [], "step_checks": [],
                     "missing_fields": [], "expected_action": "orientar", "expected_action_es_propuesta": True,
                     "n_palabras_query": len(q.split()), "ampliacion_v3": "datos_sensibles_y_acciones"})
    count = {"train": 0, "validation": 0}
    for split, idx, text, gold in ACLARACION:
        row = canon[("train", idx)]
        assert row["frase_es"] == text, (idx, row["frase_es"], text)
        sid = f"banking77-es-la/train/{idx}"
        assert sid not in taken, f"{sid} ya está en una partición"
        count[split] += 1
        rid = f"V3-{'TR' if split == 'train' else 'VA'}-aclaracion-{count[split]:03d}"
        intent = row["intent"]
        q, rules = adapt(text, fam[intent])
        check_new(q, rid)
        assert all(g in CH for g in gold), (rid, gold)
        fams = {fam[intent]} | {doc_fam.get(g[:3]) for g in gold}
        cs = [ctx(c) for c in gold + [distractor(rid, gold, fams)]]
        random.Random(rid + "/orden").shuffle(cs)
        recs.append({"id": rid, "scenario_group": rid, "split": split, "tipo_caso": "aclaracion", "intent": intent,
                     "familia": fam[intent], "category": fam[intent], "source_dataset": "banking77_es_la", "source_ids": [sid],
                     "source_text": text, "query": q, "adaptacion_peru": rules, "gold_chunk_ids": gold, "contexts": cs,
                     "context_source": "gold", "language_variant": register(q), "history": [], "expected_response": "",
                     "review_status": "pendiente_respuesta", "reviewer": "", "required_steps": [], "step_checks": [], "missing_fields": [],
                     "expected_action": "aclarar", "expected_action_es_propuesta": True, "n_palabras_query": len(q.split()),
                     "ampliacion_v3": "aclaracion"})
    if fails:
        raise SystemExit("Casos rechazados:\n" + "\n".join(fails))
    write_jsonl(OUT, recs)
    by = {}
    for r in recs:
        by[(r["split"], r["tipo_caso"])] = by.get((r["split"], r["tipo_caso"]), 0) + 1
    print(f"{OUT}: {len(recs)} registros | {by}")
    for r in recs:
        print(r["id"], "|", r["language_variant"], "|", [c["chunk_id"] for c in r["contexts"]], "|", r["query"][:90])


if __name__ == "__main__":
    main()
