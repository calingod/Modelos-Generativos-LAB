"""HISTÓRICO (28-11-2026): este generador cita G05-v1, ahora archivada en data/archive/corpus/. Su salida se movió a
data/archive/raw/ y será reemplazada por los conjuntos del corpus v2. Para volver a ejecutarlo hay que restaurar G05-v1
en data/corpus/ temporalmente (ver README, «Corpus v2 y archivo»).

Construye el TEST INDEPENDIENTE de IntentAug (borrador para revisión humana).

Fuente: SOLO el split *test* de BANKING77-es (c2d-usp/banking77-es-la, CC BY 4.0), leído del
dataset en caché y cotejado con data/raw/banking77_candidatos.csv. Nunca se usa el split train.

- 75 escenarios (15 por categoría) x 2 variantes (formal / coloquial) = 150 registros.
- Una variante es la consulta real (adaptada a Perú si hacía falta: £/€/$ -> S/, lugares del
  Reino Unido -> Lima). Si se cambió la frase, la original queda en `source_text`. La otra variante
  la redactó el equipo en el registro opuesto, conservando hechos e importes.
- incidentes_combinados: dos consultas reales de categorías distintas en un solo mensaje.
- ambiguedad_fuera_cobertura: intenciones fuera del alcance de G05 (tipo de cambio, recargas,
  comisiones) y consultas ambiguas (ver AF_LABELS).
- Respuestas de referencia con redacción PROPIA de este test (no las plantillas de
  build_seed_dataset.py), citando solo fragmentos del corpus presentes en `contexts`.
- `step_checks`: patrones GENERALES de contenido (plazos, canales, conceptos), no frases de plantilla.
- Criterio de `expected_action`: se pregunta solo si el dato faltante cambia el siguiente paso
  (regla 4 del prompt). P. ej., en un retiro sin entrega sin fecha se pregunta cuándo fue
  (decide si esperar 48 h o reclamar); en un retiro con entrega parcial no hace falta.
- Todo sale con review_status="draft", reviewer=None, split="test",
  source_dataset="banking77_test_independiente_v1".

Salidas:
  data/raw/test_independiente_v1.jsonl
  data/processed/test_independiente.jsonl   (evaluate.py --split test_independiente)
  data/raw/test_independiente_v1_reporte.json  (conteos, rótulos y verificación de duplicados)

ATENCIÓN: prepare_data.py lee data/raw/*.jsonl por defecto; ver README antes de regenerar particiones.

Uso:  python src/build_test_independiente.py
"""
from __future__ import annotations

import argparse
import collections
import csv
import difflib
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, build_messages, chunk_index, cited_ids, read_jsonl, write_jsonl  # noqa: E402
from prepare_data import b77_label_norm, norm, validate  # noqa: E402

SOURCE_DATASET = "banking77_test_independiente_v1"
MARK_RE = re.compile(r"\{([^{}|]*)\|([^{}|]*)\}")

# Rótulos (normalizados) admitidos por grupo fuera de cobertura / ambiguo; se verifican contra el dataset.
AF_LABELS = {
    "tipo_de_cambio": r"^(tipo|tasa) de cambio$",                      # exchange_rate
    "recarga_automatica": r"^recarga automatica$",                     # automatic_top_up
    "limites_de_recarga": r"^limites de recarga$",                     # top_up_limits
    "recarga_efectivo_cheque": r"^recarga(r)? (con|por) efectivo o cheque$",  # top_up_by_cash_or_cheque
    "recarga_con_tarjeta": r"^topping up by card$",                    # topping_up_by_card
    "cargo_por_transferencia": r"^(cargo por transferencia|tarifa de transferencia cobrada|cuota de transferencia cobrada)$",  # transfer_fee
    "cargo_por_retiro": r"^(cargo|carga) por retiro (de|en) efectivo$",  # cash_withdrawal_charge
    "tarjeta_no_funciona": r"^tarjeta no funciona(ndo)?$",             # card_not_working
}


def R(text: str, variant: str) -> str:
    """{coloquial|formal}"""
    return MARK_RE.sub(lambda m: m.group(1) if variant == "coloquial" else m.group(2), text)


def piece(parts=None, steps=None, ctx=None, missing=None, asks=None):
    return dict(parts=parts or [], steps=steps or [], ctx=ctx or [], missing=missing or [], asks=asks or [])


def amt_pat(x: int) -> str:
    return rf"s/ ?{x}\b"


# ------------------------------------------------------------------------- piezas de respuesta
def tr(f: dict) -> dict:
    p = piece()
    p["parts"].append("Primero, {bloquea|bloquee} la tarjeta: {puedes|puede} hacerlo en la app FinAndes Demo (Tarjetas > Bloquear tarjeta) "
                      "o por la Línea de Atención 24 horas. Yo no tengo forma de bloquearla por {ti|usted} [G01-v1-002].")
    p["steps"].append(("Indicar que bloquee la tarjeta y por qué canal", [r"bloque", r"app|aplicacion|linea"]))
    p["ctx"].append("G01-v1-002")
    if f.get("closed"):
        p["parts"].append("Como la Línea de Atención funciona las 24 horas, no hace falta esperar a que abra el banco [G01-v1-002].")
        p["steps"].append(("Indicar que puede actuar aunque el banco esté cerrado (Línea 24 horas)", [r"24 horas"]))
    if f.get("net") == "otra":
        p["parts"].append("Que el cajero sea de otro banco no cambia el trámite: se reporta en los canales de FinAndes Demo, que coordina con esa red, "
                          "y no {necesitas|necesita} acudir a la otra entidad [G01-v1-006].")
        p["steps"].append(("Aclarar que, aunque el cajero sea de otra red, se reporta en FinAndes", [r"otr[oa] (banco|red|entidad)"]))
        p["ctx"].append("G01-v1-006")
    if True:  # la reposición va siempre; en combinados (compact) se omiten solo los datos del reporte
        p["parts"].append("Por seguridad, las tarjetas que retiene un cajero se destruyen y no se devuelven; {pide|pida} una de reposición en la app "
                          "o en una agencia, y llega en 5 a 7 días hábiles [G01-v1-004].")
        p["steps"].append(("Explicar que la tarjeta no se recupera y cómo pedir una nueva, con su plazo", [r"destru|no se devuelve|no se recupera", r"5 a 7"]))
        p["ctx"].append("G01-v1-004")
        if f.get("compact"):
            return p
        if f.get("place"):
            red = "otra red" if f.get("net") == "otra" else "FinAndes Demo o de otra red"
            p["parts"].append(f"Al reportarlo, {{menciona|mencione}} el cajero ({f['place']}), la fecha, la hora aproximada y que es de {red} [G01-v1-005].")
            p["steps"].append(("Usar en el reporte el lugar que indicó el cliente", [f["place_rx"]]))
        else:
            p["parts"].append("Para el reporte se necesitan la fecha, la hora aproximada, la ubicación o el código del cajero y si pertenece a FinAndes Demo "
                              "o a otra red [G01-v1-005].")
            p["steps"].append(("Indicar los datos del reporte (fecha, hora y cajero)", [r"fecha", r"cajero|ubicacion|codigo"]))
        p["ctx"].append("G01-v1-005")
    return p


def rs(f: dict) -> dict:
    p = piece()
    kind, req, got, when = f["kind"], f.get("req"), f.get("got"), f.get("when")
    if req is not None and got is not None:
        p["parts"].append(f"{{Pediste|Usted solicitó}} S/ {req} y el cajero solo {{te|le}} entregó S/ {got}.")
        p["steps"].append(("Conservar los importes que dio el cliente", [amt_pat(req), amt_pat(got)]))
    if kind in ("sin_entrega", "ambiguo"):
        pre = "Si el cajero no {te|le} entregó el dinero y el cargo figura como retenido, " if kind == "ambiguo" else "Cuando el cargo figura como retenido, "
        p["parts"].append(pre + "lo normal es que se revierta solo en un máximo de 48 horas; si pasado ese tiempo sigue descontado, ya corresponde reclamar [G02-v1-004].")
        p["steps"].append(("Explicar la reversión automática de hasta 48 horas y cuándo reclamar", [r"48 horas"]))
        p["ctx"].append("G02-v1-004")
        if kind == "ambiguo":
            p["missing"].append("efectivo_entregado")
            p["asks"].append("si el cajero llegó a entregar{te|le} el efectivo")
        if not when:
            p["missing"].append("fecha")
            p["asks"].append("cuándo hiciste el retiro|cuándo hizo el retiro")
    p["parts"].append("El reclamo se presenta en la app (Ayuda > Reclamos > Retiro no entregado) o por la Línea de Atención 24 horas; al registrarlo "
                      "{recibirás|recibirá} un número de reclamo que conviene guardar [G02-v1-003].")
    p["steps"].append(("Indicar dónde se registra el reclamo y que guarde el número", [r"reclamo", r"app|aplicacion|linea"]))
    p["parts"].append("{Ten|Tenga} a la mano la fecha, la hora aproximada, el importe, el cajero (ubicación o código) y solo los últimos cuatro dígitos "
                      "de la tarjeta; nunca se pide el número completo [G02-v1-002].")
    p["steps"].append(("Indicar los datos del reclamo sin pedir el número completo de la tarjeta", [r"cuatro|ultimos 4|4 ultimos"]))
    p["ctx"] += ["G02-v1-003", "G02-v1-002"]
    if not f.get("compact"):
        p["parts"].append("Después, FinAndes Demo revisa el cuadre del cajero y responde en un máximo de 15 días hábiles; si se confirma que faltó efectivo, "
                          "el importe se abona en {tu|su} cuenta [G02-v1-005].")
        p["steps"].append(("Informar el plazo de respuesta (15 días hábiles)", [r"15 dias"]))
        p["ctx"].append("G02-v1-005")
    if f.get("asks") in ("cancelar", "revisar"):
        what = "anular la operación" if f["asks"] == "cancelar" else "revisar los movimientos de {tu|su} cuenta"
        p["parts"].append(f"Yo no puedo {what} ni procesar devoluciones; eso se resuelve con el reclamo [G05-v1-001].")
        p["steps"].append(("Aclarar que el asistente no ejecuta la gestión pedida", [r"no puedo"]))
        p["ctx"].append("G05-v1-001")
    return p


def tp(f: dict) -> dict:
    p = piece()
    t, el = f.get("type"), f.get("elapsed")  # el: None | "horas" | "dias"
    if t == "interbancaria":
        p["parts"].append("Entre bancos hay dos modalidades: la interbancaria inmediata suele abonarse en minutos, aunque puede tardar hasta una hora en horas "
                          "de alta demanda [G03-v1-003], y la diferida se procesa por ciclos, de modo que si se hace después de las 15:00, en fin de semana o "
                          "en feriado se abona el siguiente día hábil [G03-v1-004].")
        p["steps"].append(("Explicar plazos de inmediata y diferida", [r"inmediata", r"hora", r"dia habil"]))
        p["ctx"] += ["G03-v1-003", "G03-v1-004"]
        return p
    p["parts"].append("El plazo depende del tipo: entre cuentas FinAndes Demo la transferencia es inmediata y, si sigue pendiente más de una hora, se reporta "
                      "[G03-v1-002]; una interbancaria inmediata puede tardar hasta una hora en horas de alta demanda [G03-v1-003]; y una diferida hecha "
                      "después de las 15:00, en fin de semana o en feriado se abona el siguiente día hábil [G03-v1-004].")
    p["steps"].append(("Explicar los plazos según el tipo de transferencia", [r"inmediata", r"hora", r"dia habil"]))
    p["ctx"] += ["G03-v1-002", "G03-v1-003", "G03-v1-004"]
    if f.get("info"):
        if f.get("fastest"):
            p["parts"].append("Por eso, lo más rápido es una transferencia entre cuentas FinAndes Demo o una interbancaria inmediata [G03-v1-002] [G03-v1-003].")
        return p
    if el == "dias":
        p["parts"].append("Con los días que han pasado, ya superó el plazo de cualquier modalidad, así que corresponde reportarla.")
    else:
        p["missing"] += ["tipo_transferencia", "fecha_hora"] if not el else ["tipo_transferencia"]
        p["asks"].append("qué tipo de transferencia fue y cuándo la hiciste|qué tipo de transferencia fue y cuándo la realizó" if not el
                         else "qué tipo de transferencia fue")
    p["parts"].append("{Puedes|Puede} reportarla en la app, en Ayuda > Transferencias, o en la Línea de Atención 24 horas [G03-v1-007], con el tipo de "
                      "transferencia, la fecha y hora, el importe, la entidad de destino y el número de operación de la constancia; sin compartir {tu|su} "
                      "clave digital [G03-v1-005].")
    p["steps"].append(("Indicar dónde reportarla y con qué datos", [r"report", r"numero de operacion|constancia"]))
    p["ctx"] += ["G03-v1-007", "G03-v1-005"]
    if f.get("asks") == "verificar":
        p["parts"].append("Yo no puedo consultar el estado de la operación; eso se revisa en esos canales [G05-v1-001].")
        p["steps"].append(("Aclarar que el asistente no consulta estados", [r"no puedo"]))
        p["ctx"].append("G05-v1-001")
    return p


def af(f: dict) -> dict:
    k = f["kind"]
    cover = "Mi ayuda se limita a tarjetas retenidas por cajeros, retiros cobrados sin entrega de efectivo y transferencias pendientes [G05-v1-002]."
    if k in ("cambio", "recarga"):
        tema = {"cambio": "el tipo de cambio", "recarga": "las recargas"}[k]
        return piece(parts=[f"No puedo {{orientarte|orientarle}} sobre {tema}: es un tema fuera de mi cobertura [G05-v1-003].", cover,
                            "Un asesor puede {atenderte|atenderle} en la Línea de Atención 24 horas o en el chat de la app [G05-v1-003]."],
                     steps=[("Indicar que el tema está fuera de cobertura", [r"fuera de|no (cubr|puedo|esta)"]), ("Ofrecer contacto con un asesor", [r"asesor"])],
                     ctx=["G05-v1-003", "G05-v1-002"])
    if k == "comision":
        parts = ["Las guías que tengo no incluyen información sobre comisiones, así que no {te|le} voy a dar una cifra que podría ser incorrecta [G05-v1-004]."]
        steps = [("Reconocer que la evidencia no cubre comisiones y no inventar montos", [r"no (tengo|incluyen|cuento|dispongo|puedo)|no figura"])]
        ctx = ["G05-v1-004", "G04-v1-003"]
        if f.get("charged"):
            parts.append("Tampoco puedo revisar los movimientos de {tu|su} cuenta [G05-v1-001].")
            ctx.append("G05-v1-001")
        parts.append("Un asesor puede {revisarlo contigo|revisarlo con usted} en la Línea de Atención 24 horas o en el chat de la app [G04-v1-003].")
        steps.append(("Ofrecer contacto con un asesor", [r"asesor"]))
        return piece(parts=parts, steps=steps, ctx=ctx)
    if k == "tarjeta":
        return piece(parts=[cover.replace("Mi ayuda se limita", "Puedo {ayudarte|ayudarle}").replace("a tarjetas", "con tarjetas"),
                            "Si es otro tipo de falla de la tarjeta, un asesor puede revisarla en la Línea de Atención 24 horas o en el chat de la app [G04-v1-003]."],
                     steps=[("Pedir que precise qué ocurre con la tarjeta", [r"\?"]), ("Delimitar los temas que cubre", [r"cajero|retir|transfer"])],
                     ctx=["G05-v1-002", "G04-v1-003"], missing=["tipo_incidente"],
                     asks=["qué pasa exactamente con la tarjeta: si un cajero se quedó con ella o si {te|le} rechazan las operaciones"])
    if k == "dinero":
        return piece(parts=[cover,
                            "Si {crees|cree} que alguien usó la tarjeta sin {tu|su} permiso, {bloquéala|bloquéela} ya desde la app o la Línea de Atención 24 horas "
                            "y luego {habla|hable} con un asesor [G04-v1-004]."],
                     steps=[("Pedir que precise de dónde falta el dinero", [r"\?"]), ("Indicar el bloqueo ante sospecha de uso no autorizado", [r"bloque"])],
                     ctx=["G05-v1-002", "G04-v1-004"], missing=["tipo_incidente"],
                     asks=["si el dinero que falta corresponde a un retiro en cajero, a una transferencia o a un pago con la tarjeta"])
    raise ValueError(k)


PIECE = {"TR": tr, "RS": rs, "TP": tp, "AF": af}
CB_INTRO = {"TR": "una tarjeta retenida", "RS": "un problema con un retiro de efectivo", "TP": "una transferencia que no se refleja"}

# ------------------------------------------------------------------------- escenarios
# src: índices del split test (banking77-es-la/test/<i>); real: registro de la consulta real;
# adapt: texto real adaptado a Perú (si se cambió); alt: variante redactada en el registro opuesto.
TR_S = [
    dict(src=[1920], real="formal", alt="oye q hago si el cajero se 'roba' mi tarjeta?", f={}),
    dict(src=[1921], real="formal", alt="cómo recupero mi tarjeta del cajero? se quedó adentro", f={}),
    dict(src=[1923], real="formal", alt="el cajero se tragó mi tarjeta y necesito una ya, q hago?", f={}),
    dict(src=[1925], real="formal", alt="el cajero se quedó con mi tarjeta :(", f={}),
    dict(src=[1928], real="formal", alt="el cajero no me devolvió la tarjeta!!", f={}),
    dict(src=[1933], real="formal", adapt="El cajero automático de otro banco en la avenida Larco, en Miraflores, tragó mi tarjeta. ¿Cómo puedo recuperarla?",
         alt="el cajero de otro banco en la av. Larco en Miraflores se tragó mi tarjeta, cómo la recupero?",
         f=dict(net="otra", place="avenida Larco, Miraflores", place_rx=r"larco")),
    dict(src=[1937], real="formal", alt="un cajero me confiscó la tarjeta, cómo la recupero?", f={}),
    dict(src=[1942], real="coloquial", alt="No logro retirar mi tarjeta del cajero automático. ¿Podría ayudarme, por favor?", f={}),
    dict(src=[1945], real="formal", alt="el cajero me retuvo la tarjeta", f={}),
    dict(src=[1947], real="coloquial", alt="El cajero automático acaba de retener mi tarjeta. Necesito una nueva lo antes posible.", f={}),
    dict(src=[1949], real="formal", alt="mi tarjeta se quedó atascada en el cajero, q hago?", f={}),
    dict(src=[1953], real="formal", alt="estaba sacando plata y ya no pude recuperar mi tarjeta", f={}),
    dict(src=[1955], real="formal",
         adapt="El cajero automático de otro banco en el jirón de la Unión, en el Centro de Lima, no me devolvió mi tarjeta. ¿Qué debo hacer ahora que el banco está cerrado?",
         alt="el cajero de otro banco en el jirón de la Unión (centro de Lima) no me devolvió la tarjeta y el banco ya cerró, q hago?",
         f=dict(net="otra", place="jirón de la Unión, Centro de Lima", place_rx=r"union", closed=True)),
    dict(src=[1957], real="formal", alt="fui a un cajero y se tragó mi tarjeta", f={}),
    dict(src=[1958], real="coloquial",
         adapt="¿¡Qué diablos!? Intenté retirar algo de dinero en un cajero de otro banco en la avenida Arequipa y, sin previo aviso, mi tarjeta desapareció en la máquina. "
               "El banco ya estaba cerrado, así que no pude hacer nada. ¿Cómo puedo recuperarla?",
         alt="Intenté retirar dinero en un cajero de otro banco en la avenida Arequipa y, sin previo aviso, la máquina retuvo mi tarjeta. "
             "El banco ya había cerrado y no pude hacer nada. ¿Cómo puedo recuperarla?",
         f=dict(net="otra", place="avenida Arequipa", place_rx=r"arequipa", closed=True)),
]
RS_S = [
    dict(src=[760], real="formal",
         adapt="No sé si esto es un problema con el cajero automático o con mi cuenta, pero acabo de intentar retirar S/ 150 del cajero automático en el que estoy ahora "
               "y solo me dio S/ 50. ¿Es un error o qué está pasando exactamente?",
         alt="no sé si es el cajero o mi cuenta, pero acabo de sacar S/ 150 en el cajero donde estoy y solo me botó S/ 50, es un error o q pasa?",
         f=dict(kind="parcial", req=150, got=50, when="hoy")),
    dict(src=[761], real="formal", alt="el cajero no me dio toda la plata q pedí", f=dict(kind="parcial")),
    dict(src=[769], real="formal", alt="hola, acabo de sacar plata del cajero y me dio menos, pero en la app sale el monto completo. cómo recupero lo q falta?",
         f=dict(kind="parcial", when="hoy")),
    dict(src=[772], real="formal", alt="cómo pido q me devuelvan la plata? el cajero me dio menos y en la app sale lo q me cobraron",
         f=dict(kind="parcial")),
    dict(src=[776], real="formal", adapt="¿Por qué solo recibí S/ 20 cuando intenté obtener S/ 100?", alt="xq solo me salieron S/ 20 si pedí S/ 100?",
         f=dict(kind="parcial", req=100, got=20)),
    dict(src=[788], real="formal", alt="el cajero me dio menos plata de la q pedí", f=dict(kind="parcial")),
    dict(src=[790], real="formal",
         adapt="¿Qué debo hacer si el cajero automático no me dio la cantidad correcta que retiré? Saqué S/ 300 y el cajero automático me dio S/ 100.",
         alt="q hago si el cajero no me dio lo q saqué? saqué S/ 300 y me dio S/ 100 nomás", f=dict(kind="parcial", req=300, got=100)),
    dict(src=[201], real="formal", alt="hoy temprano el cajero me rechazó la tarjeta pero la operación sale pendiente, cancélala porfa q no recibí mi plata",
         f=dict(kind="sin_entrega", when="hoy", asks="cancelar")),
    dict(src=[203], real="coloquial",
         alt="Buenas tardes. Hace un rato intenté retirar dinero, pero el cajero no funcionó, y ahora la operación figura en proceso. ¿Podría revisar qué ocurre? "
             "No deseo que se me cobre un dinero que no recibí.",
         f=dict(kind="sin_entrega", when="hoy", asks="revisar")),
    dict(src=[206], real="formal", alt="quise sacar plata del cajero, no salió nada y la operación sigue pendiente, cómo así?", f=dict(kind="sin_entrega")),
    dict(src=[210], real="coloquial",
         alt="Buenos días. Utilicé el cajero automático del centro de la ciudad para retirar efectivo, pero rechazó mi tarjeta y mi cuenta muestra la operación como "
             "pendiente. No recibí el dinero; le solicito cancelar esa transacción.",
         f=dict(kind="sin_entrega", asks="cancelar")),
    dict(src=[219], real="formal", alt="hola, el cajero del teatro del centro me rechazó la tarjeta pero en mi cuenta sale pendiente y no recibí la plata, q significa eso?",
         f=dict(kind="sin_entrega")),
    dict(src=[232], real="formal", alt="quise sacar plata con mi tarjeta y no funcionó, después vi q la operación sigue en proceso, q pasa?", f=dict(kind="sin_entrega")),
    dict(src=[200], real="formal", alt="mi retiro sigue pendiente, xq?", f=dict(kind="ambiguo")),
    dict(src=[213], real="coloquial", alt="Mi retiro en el cajero automático continúa figurando como pendiente.", f=dict(kind="ambiguo")),
]
TP_S = [
    dict(src=[1840], real="formal", alt="hice la transfe y sale pendiente, xq?", f={}),
    dict(src=[1843], real="formal", alt="tengo una transfe pendiente", f={}),
    dict(src=[1878], real="formal", alt="no entiendo xq mi transfe todavía puede estar pendiente", f={}),
    dict(src=[1849], real="formal", alt="mandé mi transferencia y ya lleva buen rato pendiente, q la está demorando? xq no se completa?", f={}),
    dict(src=[1855], real="formal", alt="transferí plata ayer y todavía no aparece", f=dict(elapsed="horas")),
    dict(src=[1861], real="formal", alt="ya revisé 2 veces los datos de la cuenta y están bien, la transfe sigue pendiente desde hace siglos, q hago ahora?", f={}),
    dict(src=[1869], real="formal", alt="hice una transfe hace 12 horas y sigue pendiente, xq?", f=dict(elapsed="horas")),
    dict(src=[843], real="formal", alt="hice una transferencia pero a la persona no le aparece", f={}),
    dict(src=[847], real="formal", alt="transferí plata y la persona dice q no le llegó, xq será?", f={}),
    dict(src=[856], real="formal",
         alt="hace un par de días le transferí el pago de la renta al dueño de mi nuevo depa y dice q no le llega, aunque a mí me sale completada. "
             "el nro de cuenta está bien, ya lo revisé. puedes ver si de verdad se completó?",
         f=dict(elapsed="dias", asks="verificar")),
    dict(src=[862], real="formal",
         alt="tengo un problema con una transfe, le mandé plata a un amigo hace un par de horas y todavía no le llega, xq? cuánto se demoran las transferencias?",
         f=dict(elapsed="horas")),
    dict(src=[871], real="formal", alt="le mandé plata a mi amiga hace unas horas y todavía no le llega, ella la necesita urgente, cuánto se demora?", f=dict(elapsed="horas")),
    dict(src=[2047], real="formal", alt="cuál es la forma más rápida de hacer una transfe?", f=dict(info=True, fastest=True)),
    dict(src=[2063], real="formal", alt="cuánto se demora una transferencia?", f=dict(info=True)),
    dict(src=[2069], real="formal", alt="cuánto se demora pasar plata de un banco a otro?", f=dict(type="interbancaria", info=True)),
]
# Combinados: (código, f) por cada consulta, en el orden en que aparecen en el mensaje.
CB_S = [
    dict(src=[1927, 764], kinds=[("TR", {}), ("RS", dict(kind="parcial"))], real="formal",
         alt="creo q el cajero se comió mi tarjeta, y encima me dio menos plata de la q pedí"),
    dict(src=[1930, 781], kinds=[("TR", {}), ("RS", dict(kind="parcial", req=100, got=20))], real="formal",
         adapt=["¡El cajero automático no me devuelve mi tarjeta!", "Pedí S/ 100 en efectivo, pero solo recibí S/ 20."],
         alt="el cajero no me devuelve la tarjeta!! y pedí S/ 100 y solo me dio S/ 20"),
    dict(src=[218, 1935], kinds=[("RS", dict(kind="sin_entrega", asks="revisar")), ("TR", {})], real="coloquial",
         alt="Buenas tardes. Intenté retirar dinero, pero el cajero no funcionaba y la operación sigue en proceso. ¿Podría revisar qué ocurre? "
             "No deseo que se me cobre un dinero que no recibí. Además, el cajero retuvo mi tarjeta."),
    dict(src=[1939, 771], kinds=[("TR", {}), ("RS", dict(kind="parcial"))], real="formal",
         alt="el cajero todavía tiene mi tarjeta y tampoco me dio toda la plata q pedí"),
    dict(src=[1950, 797], kinds=[("TR", {}), ("RS", dict(kind="parcial"))], real="formal",
         alt="estaba sacando plata, no puedo recuperar mi tarjeta y encima el cajero no me dio el monto correcto"),
    dict(src=[1956, 774], kinds=[("TR", {}), ("RS", dict(kind="parcial"))], real="formal",
         alt="el cajero no me va a devolver mi tarjeta, y xq no me dieron toda la plata q pedí?"),
    dict(src=[1946, 1845], kinds=[("TR", {}), ("TP", {})], real="formal", alt="ayuda! el cajero no me devuelve la tarjeta y la transfe q hice sigue pendiente"),
    dict(src=[1952, 1852], kinds=[("TR", {}), ("TP", {})], real="formal", alt="el cajero se tragó mi tarjeta y mi transferencia sigue saliendo pendiente"),
    dict(src=[1938, 848], kinds=[("TR", {}), ("TP", {})], real="formal", alt="q hago si el cajero se quedó con mi tarjeta? y la transfe q hice no llega"),
    dict(src=[1940, 859], kinds=[("TR", {}), ("TP", {})], real="formal", alt="q hago si un cajero se comió mi tarjeta? y mandé plata y no la han recibido"),
    dict(src=[792, 1858], kinds=[("RS", dict(kind="parcial")), ("TP", {})], real="formal",
         alt="no me dieron toda la plata q pedí, y xq mi transfe todavía no se completa?"),
    dict(src=[762, 1877], kinds=[("RS", dict(kind="parcial")), ("TP", {})], real="formal",
         alt="xq el cajero me dio menos plata? y mi transferencia todavía no se procesa"),
    dict(src=[783, 850], kinds=[("RS", dict(kind="parcial")), ("TP", {})], real="formal",
         alt="saqué plata y no me dieron el monto completo, y una plata q transferí no llegó"),
    dict(src=[795, 872], kinds=[("RS", dict(kind="parcial")), ("TP", {})], real="formal",
         alt="el cajero no me dio lo q pedí y la persona a la q le mandé plata todavía no la recibe!"),
    dict(src=[779, 841], kinds=[("RS", dict(kind="parcial", req=100, got=20)), ("TP", {})], real="formal",
         adapt=["Intenté obtener S/ 100, pero solo obtuve S/ 20.", "Mi transferencia de dinero no ha llegado."],
         alt="quise sacar S/ 100 y solo me salieron S/ 20, y mi transfe no llega"),
]
AF_S = [
    dict(src=[84], lab="tipo_de_cambio", real="formal", alt="dónde veo el tipo de cambio?", f=dict(kind="cambio"), action="derivar", sub="fuera_cobertura"),
    dict(src=[91], lab="tipo_de_cambio", real="formal", alt="a cuánto está el cambio ahorita?", f=dict(kind="cambio"), action="derivar", sub="fuera_cobertura"),
    dict(src=[105], lab="tipo_de_cambio", real="formal", alt="cuánto me darían con el tipo de cambio?", f=dict(kind="cambio"), action="derivar", sub="fuera_cobertura"),
    dict(src=[112], lab="tipo_de_cambio", real="formal", alt="estoy tratando de saber a cómo está el cambio hoy", f=dict(kind="cambio"), action="derivar", sub="fuera_cobertura"),
    dict(src=[324], lab="recarga_automatica", real="formal", alt="cómo uso lo de la recarga automática?", f=dict(kind="recarga"), action="derivar", sub="fuera_cobertura"),
    dict(src=[727], lab="limites_de_recarga", real="formal", alt="cuánto es lo máximo q puedo recargar?", f=dict(kind="recarga"), action="derivar", sub="fuera_cobertura"),
    dict(src=[2441], lab="recarga_efectivo_cheque", real="formal", alt="cómo recargo con efectivo?", f=dict(kind="recarga"), action="derivar", sub="fuera_cobertura"),
    dict(src=[1324], lab="recarga_con_tarjeta", real="formal", alt="cómo recargo mi tarjeta con la app? soy nuevo en esto", f=dict(kind="recarga"), action="derivar", sub="fuera_cobertura"),
    dict(src=[2201], lab="cargo_por_transferencia", real="formal", alt="me cobraron una comisión por mi transfe", f=dict(kind="comision", charged=True), action="derivar", sub="evidencia_insuficiente"),
    dict(src=[2212], lab="cargo_por_transferencia", real="formal", alt="cobran algo por las transferencias?", f=dict(kind="comision"), action="derivar", sub="evidencia_insuficiente"),
    dict(src=[2889], lab="cargo_por_retiro", real="formal", alt="xq me cobraron una comisión por sacar plata?", f=dict(kind="comision", charged=True), action="derivar", sub="evidencia_insuficiente"),
    dict(src=[2897], lab="cargo_por_retiro", real="formal",
         alt="ya están cobrando por sacar plata? pensé q era gratis y de la nada me sale una comisión, cuánto tengo q pagar?",
         f=dict(kind="comision", charged=True), action="derivar", sub="evidencia_insuficiente"),
    dict(src=[365], lab="tarjeta_no_funciona", real="formal", alt="mi tarjeta no funca", f=dict(kind="tarjeta"), action="aclarar", sub="ambigua"),
    dict(src=[387], lab="tarjeta_no_funciona", real="formal", alt="no puedo usar mi tarjeta, q pasa?", f=dict(kind="tarjeta"), action="aclarar", sub="ambigua"),
    dict(src=[1321], lab="recarga_con_tarjeta", real="coloquial", alt="¿Dónde está mi dinero? Estaba usando mi tarjeta y desapareció.",
         f=dict(kind="dinero"), action="aclarar", sub="ambigua"),
]


# ------------------------------------------------------------------------- ensamblado
def compose(pieces: list[dict], variant: str, intro: str | None = None):
    parts, steps, ctx, missing, asks = ([R(intro, variant)] if intro else []), [], [], [], []
    for p in pieces:
        parts += [R(x, variant) for x in p["parts"]]
        steps += p["steps"]; ctx += p["ctx"]; missing += p["missing"]
        for a in p["asks"]:
            if "|" in a and not MARK_RE.search(a):
                a = a.split("|")[0] if variant == "coloquial" else a.split("|")[1]
            asks.append(R(a, variant))
    if asks:
        parts.append(R("¿{Me cuentas|Me indica} ", variant) + " y ".join(asks) + "?")
    return " ".join(parts), steps, list(dict.fromkeys(ctx)), list(dict.fromkeys(missing)), bool(asks)


def make_record(code: str, n: int, variant: str, query: str, response: str, steps, ctx_ids, missing, action, cat, src, source_text,
                modified, sub, rng, chunks):
    docs = {c.split("-")[0] for c in ctx_ids}
    pool = sorted(k for k in chunks if k.split("-")[0] not in docs)
    ctx_ids = list(ctx_ids) + [rng.choice(pool)]  # un distractor de otro documento, como en el entrenamiento
    rng.shuffle(ctx_ids)
    bad = [c for c in cited_ids(response) if c not in ctx_ids]
    assert not bad, (code, n, bad)
    group = f"TI-{code}-{n:03d}"
    return {
        "id": f"{group}-{'F' if variant == 'formal' else 'C'}",
        "scenario_group": group,
        "category": cat,
        "source_dataset": SOURCE_DATASET,
        "source_ids": [f"banking77-es-la/test/{i}" for i in src],
        "source_text": source_text,
        "source_modified": modified,
        "query_origin": "banking77" if modified is not None else "redactada_equipo",
        "split": "test",
        "review_status": "draft",
        "reviewer": None,
        "history": [],
        "query": query,
        "contexts": [{"chunk_id": c, "entity": chunks[c]["entity"], "title": chunks[c]["title"], "text": chunks[c]["text"]} for c in ctx_ids],
        "gold_chunk_ids": [c for c in ctx_ids if c in cited_ids(response)],
        "expected_response": response,
        "required_steps": [s for s, _ in steps],
        "step_checks": [pats for _, pats in steps],
        "missing_fields": missing,
        "expected_action": action,
        "language_variant": variant,
        "subcategory": sub,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=2027)
    ap.add_argument("--tokenizer", default="Qwen/Qwen2.5-1.5B-Instruct")
    ap.add_argument("--revision", default="989aa7980e4cf806f80c7fef2b1adb7bc71aa306")
    args = ap.parse_args()
    rng = random.Random(args.seed)
    chunks = chunk_index()

    # 1) consultas reales: SOLO split test, cotejadas con el dataset en caché y con el CSV de candidatas
    from datasets import load_dataset
    test = load_dataset("c2d-usp/banking77-es-la")["test"]
    cand = {r["source_id"]: r for r in csv.DictReader(open(ROOT / "data" / "raw" / "banking77_candidatos.csv", encoding="utf-8-sig"))}

    def real(i: int) -> dict:
        row = test[i]
        sid = f"banking77-es-la/test/{i}"
        if sid in cand:
            assert cand[sid]["frase"] == row["frase"] and cand[sid]["split_origen"] == "test", sid
        return {"frase": row["frase"], "rotulo": row["rotulo"], "intent": cand.get(sid, {}).get("intent_canonico")}

    expected_intents = {"TR": {"card_swallowed"}, "RS": {"wrong_amount_of_cash_received", "pending_cash_withdrawal"},
                        "TP": {"pending_transfer", "transfer_not_received_by_recipient", "transfer_timing"}}
    rows, used_src, labels_used = [], collections.Counter(), collections.defaultdict(collections.Counter)

    def emit(code, n, cat, sc, real_text, source_text, modified, resp_pieces, action=None, intro=None, sub=""):
        for variant in ("formal", "coloquial"):
            is_real = variant == sc["real"]
            q = real_text if is_real else sc["alt"]
            resp, steps, ctx, missing, asked = compose(resp_pieces, variant, intro)
            act = action or ("orientar_y_aclarar" if asked else "orientar")
            rows.append(make_record(code, n, variant, q, resp, steps, ctx, missing, act, cat, sc["src"],
                                    source_text if is_real else source_text, modified if is_real else None, sub, rng, chunks))

    for code, cat, specs in (("TR", "tarjeta_retenida", TR_S), ("RS", "retiro_sin_efectivo", RS_S), ("TP", "transferencia_pendiente", TP_S)):
        for n, sc in enumerate(specs, 1):
            rr = real(sc["src"][0]); used_src[sc["src"][0]] += 1
            assert rr["intent"] in expected_intents[code], (code, sc["src"], rr)
            labels_used[cat][f"{rr['intent']} ({rr['rotulo']})"] += 1
            text = sc.get("adapt") or rr["frase"]
            emit(code, n, cat, sc, text, [rr["frase"]], bool(sc.get("adapt")), [PIECE[code](sc["f"])])
    for n, sc in enumerate(CB_S, 1):
        reals = [real(i) for i in sc["src"]]
        codes = [k for k, _ in sc["kinds"]]
        assert len(set(codes)) == 2, sc["src"]
        for (k, _), rr, i in zip(sc["kinds"], reals, sc["src"]):
            assert rr["intent"] in expected_intents[k], (k, i, rr)
            labels_used["incidentes_combinados"][f"{rr['intent']} ({rr['rotulo']})"] += 1
            used_src[i] += 1
        texts = sc.get("adapt") or [r["frase"] for r in reals]
        modified = bool(sc.get("adapt"))
        # la tarjeta retenida va primero en la respuesta (el bloqueo es lo urgente), sin importar el orden del mensaje
        kinds = sorted(sc["kinds"], key=lambda kf: kf[0] != "TR")
        pcs = [PIECE[k](dict(f, compact=True) if k == "TR" else f) for k, f in kinds]
        order = [k for k, _ in kinds]
        intro = "{Veo|Entiendo} que son dos problemas: " + CB_INTRO[order[0]] + " y " + CB_INTRO[order[1]] + ". {Vamos|Vayamos} por partes."
        emit("CB", n, "incidentes_combinados", sc, " ".join(texts), [r["frase"] for r in reals], modified, pcs, intro=intro)
    for n, sc in enumerate(AF_S, 1):
        rr = real(sc["src"][0]); used_src[sc["src"][0]] += 1
        assert re.search(AF_LABELS[sc["lab"]], b77_label_norm(rr["rotulo"])), (sc["src"], rr["rotulo"])
        labels_used["ambiguedad_fuera_cobertura"][f"{sc['lab']} ({rr['rotulo']})"] += 1
        emit("AF", n, "ambiguedad_fuera_cobertura", sc, rr["frase"], [rr["frase"]], False, [af(sc["f"])], action=sc["action"], sub=sc["sub"])
    assert not [i for i, c in used_src.items() if c > 1], "consulta real reutilizada"

    # 2) validación de esquema y duplicados (normalizados y casi duplicados) contra train/validation y dentro del test
    corpus_ids = set(chunks)
    errs = {r["id"]: validate(r, corpus_ids) for r in rows}
    errs = {k: v for k, v in errs.items() if v}
    ref = []
    for sp in ("train", "validation"):  # nunca test.jsonl
        ref += [(sp, r["id"], norm(r["query"])) for r in read_jsonl(ROOT / "data" / "processed" / f"{sp}.jsonl")]
    dups = []
    for r in rows:
        q = norm(r["query"])
        for sp, rid, rq in ref:
            ratio = difflib.SequenceMatcher(None, q, rq).ratio()
            if q == rq or ratio >= 0.85:
                dups.append({"id": r["id"], "contra": f"{sp}:{rid}", "ratio": round(ratio, 3)})
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            if a["scenario_group"] == b["scenario_group"]:
                continue
            ratio = difflib.SequenceMatcher(None, norm(a["query"]), norm(b["query"])).ratio()
            if ratio >= 0.85:
                dups.append({"id": a["id"], "contra": f"test_independiente:{b['id']}", "ratio": round(ratio, 3)})

    # 3) longitudes con el tokenizer de Qwen (opcional)
    try:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(args.tokenizer, revision=args.revision)
        for r in rows:
            text = tok.apply_chat_template(build_messages(r, include_target=True), tokenize=False)
            r["n_tokens"] = len(tok(text, add_special_tokens=False)["input_ids"])
            r["n_tokens_respuesta"] = len(tok(r["expected_response"], add_special_tokens=False)["input_ids"])
    except Exception as e:  # noqa: BLE001
        print("Aviso: sin tokenizer, no se miden longitudes:", e)

    raw_out = ROOT / "data" / "raw" / "test_independiente_v1.jsonl"
    proc_out = ROOT / "data" / "processed" / "test_independiente.jsonl"
    write_jsonl(raw_out, rows)
    write_jsonl(proc_out, sorted([r for r in rows if r["id"] not in errs], key=lambda x: x["id"]))
    rep = {
        "n": len(rows), "escenarios": len({r["scenario_group"] for r in rows}),
        "por_categoria": dict(collections.Counter(r["category"] for r in rows)),
        "por_variante": dict(collections.Counter(r["language_variant"] for r in rows)),
        "por_categoria_variante": {f"{c}|{v}": n for (c, v), n in collections.Counter((r["category"], r["language_variant"]) for r in rows).items()},
        "por_accion": dict(collections.Counter(r["expected_action"] for r in rows)),
        "origen_consulta": dict(collections.Counter(r["query_origin"] for r in rows)),
        "consultas_reales_adaptadas": sum(1 for r in rows if r["source_modified"]),
        "rotulos_usados": {c: dict(v) for c, v in labels_used.items()},
        "errores_esquema": errs, "duplicados_o_casi": dups,
        "n_tokens": {"max": max(r.get("n_tokens", 0) for r in rows), "max_respuesta": max(r.get("n_tokens_respuesta", 0) for r in rows)},
    }
    (ROOT / "data" / "raw" / "test_independiente_v1_reporte.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    if errs or dups:
        raise SystemExit("Hay errores de esquema o duplicados: revisar el reporte.")


if __name__ == "__main__":
    main()
