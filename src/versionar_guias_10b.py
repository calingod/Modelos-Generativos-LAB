"""Aplica la revisión de guías de José (R2) y Marlon (R1) con las decisiones D1–D11 de Marlon.md (12-12-2026).

Regla de versiones: cada guía modificada sube de versión; la anterior se mueve a data/archive/corpus/ (no se borra).
Se reemplaza solo el texto de las secciones listadas en CAMBIOS; el título y el orden de las secciones no cambian, así que
el número de fragmento se conserva (G01-v2-003 → G01-v3-003). Escribe data/corpus/revision_guias/aplicacion_10b.md.

  python src/versionar_guias_10b.py            # muestra el plan
  python src/versionar_guias_10b.py --escribir
"""
from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus"
ARCHIVE = ROOT / "data" / "archive" / "corpus"
FECHA = "2026-12-12"
HORARIO = "de lunes a viernes de 9:00 a 18:00 y los sábados de 9:00 a 13:00"
NUMERO = "Línea de Atención 24 horas, cuyo número figura en la app y en el reverso de la tarjeta"

# (guía, n.º de sección) -> (texto nuevo, origen). Origen: M = Marlon, J = José, MJ = ambos; D# = decisión de Marlon.md.
CAMBIOS: dict[tuple[str, int], tuple[str, str]] = {
    ("G01", 1): ("Si el cajero automático no devolvió la tarjeta, se la tragó, se quedó con ella o la tarjeta quedó atascada, "
                 "el cliente espera unos segundos y revisa si la pantalla muestra algún mensaje. Si la tarjeta no sale, lo "
                 "primero es bloquearla desde la app FinAndes Demo, en Tarjetas > Bloquear tarjeta, o llamando a la Línea de "
                 "Atención 24 horas. Después, reporta la retención y solicita una tarjeta de reposición. El asistente virtual "
                 "no puede bloquear tarjetas; solo indica cómo hacerlo.", "M (adaptado a tercera persona)"),
    ("G01", 2): ("Las tarjetas retenidas por un cajero no se devuelven al cliente; se destruyen por seguridad, aunque el cajero "
                 "sea de la red aliada de FinAndes Demo. Para tener una tarjeta otra vez, el cliente solicita una tarjeta de "
                 "reposición desde la app o en una agencia. La tarjeta nueva no tiene costo y se entrega en un plazo de 5 a 7 "
                 "días hábiles contados desde la solicitud de reposición.", "M, D6, D10"),
    ("G01", 3): ("Para reportar que el cajero se quedó con la tarjeta, el cliente usa la app o la Línea de Atención 24 horas e "
                 "indica la fecha, la hora aproximada, la ubicación o el código del cajero y si el cajero es de la red aliada "
                 "de FinAndes Demo o de otra red. Después del reporte, el cliente revisa sus movimientos en la app por si "
                 "aparece alguna operación que no reconoce.", "M, D10 (+ sugerencia opcional)"),
    ("G01", 4): ("Si el cajero que retuvo la tarjeta es de otro banco o de otra entidad, el cliente igual la bloquea y la reporta "
                 "en los canales de FinAndes Demo (app o Línea de Atención 24 horas). No necesita acudir al otro banco: "
                 "FinAndes Demo coordina con esa red.", "M"),
    ("G02", 1): ("Un retiro en cajero puede aparecer en la app como pendiente o retenido. Si el cliente recibió el efectivo, es "
                 "normal: el movimiento se confirma en un plazo de hasta 48 horas desde el retiro y no se cobra dos veces. Si "
                 "el cajero no entregó el dinero, el importe retenido se revierte de forma automática en hasta 48 horas desde "
                 "el intento de retiro; si después de ese plazo sigue descontado, el cliente debe registrar un reclamo. Si el "
                 "cajero entregó una cantidad menor a la pedida, el cliente registra el reclamo sin esperar las 48 horas.",
                 "MJ, D1, D2"),
    ("G02", 2): ("Si el cajero no entregó el efectivo o entregó una cantidad menor a la pedida, el reclamo incluye la fecha, la "
                 "hora aproximada, el importe pedido y el recibido, la ubicación o el código del cajero y los últimos cuatro "
                 "dígitos de la tarjeta. Si el cajero emitió una constancia, el cliente debe conservarla: es la principal "
                 "evidencia del reclamo; si no la emitió, el reclamo se registra igual con estos datos. FinAndes Demo verifica "
                 "lo informado con el cuadre del cajero y los registros de la operación; el cliente no necesita presentar otra "
                 "prueba. Nunca se solicita el número completo de la tarjeta.", "M (sugerencia opcional)"),
    ("G02", 3): ("El cliente registra el reclamo por un retiro no entregado o por una cantidad incorrecta de efectivo en la app "
                 f"FinAndes Demo, en Ayuda > Reclamos > Retiro no entregado, o llamando a la {NUMERO}. Al registrarlo recibe "
                 "un número de reclamo que debe guardar.", "M"),
    ("G03", 3): ("Las transferencias interbancarias inmediatas suelen abonarse en pocos minutos, pero pueden tardar hasta una "
                 "hora en horarios de alta demanda. Si después de una hora no se abonó, el cliente debe reportarla.", "M"),
    ("G03", 4): ("Las transferencias interbancarias diferidas se procesan por ciclos. Las realizadas en día hábil antes de las "
                 "15:00 horas se abonan el mismo día; las realizadas desde las 15:00 horas (incluidas las 15:00 en punto), en "
                 "fin de semana o en feriado se abonan el siguiente día hábil.", "MJ, D3"),
    ("G03", 6): ("Si la entidad de destino rechaza la transferencia, por ejemplo por datos de cuenta incorrectos, el importe se "
                 "devuelve a la cuenta de origen en un plazo de hasta 2 días hábiles contados desde que la transferencia "
                 "figura como rechazada en la app.", "M"),
    ("G03", 7): (f"El cliente reporta la transferencia en la app FinAndes Demo, en Ayuda > Transferencias, o en la {NUMERO}.",
                 "M"),
    ("G04", 1): ("Los canales oficiales de FinAndes Demo son la app FinAndes Demo y su chat, la Línea de Atención 24 horas, "
                 "cuyo número figura en la app y en el reverso de la tarjeta, y las agencias.", "M"),
    ("G04", 2): ("FinAndes Demo nunca solicita por chat, llamada o mensaje el PIN, la clave digital, los códigos de "
                 "verificación, el número completo de la tarjeta ni el código de seguridad CVV. Si alguien los pide en nombre "
                 "de FinAndes Demo, el cliente no debe entregarlos. Si ya compartió alguno, debe bloquear la tarjeta, cambiar "
                 "su clave de la app y llamar a la Línea de Atención 24 horas.", "M"),
    ("G04", 3): ("El cliente puede pedir hablar con un asesor en la Línea de Atención 24 horas o en el chat de la app, que "
                 f"también atiende las 24 horas, o acudir a una agencia {HORARIO}. Las gestiones que requieren autenticación "
                 "se completan en esos canales.", "M, D5"),
    ("G05", 3): ("Consultas sobre préstamos, hipotecas, sobregiros, tarjetas de crédito nuevas, inversiones, seguros, depósitos "
                 "a plazo, cuentas para empresas, transferencias internacionales, cheques, criptomonedas, códigos de "
                 "verificación de recargas y recargas de saldo de celular están fuera de la cobertura del asistente. En esos "
                 f"casos el asistente lo indica y ofrece contacto con un asesor por la {NUMERO}, o por el chat de la app. Para "
                 "cheques y transferencias con el extranjero, el asistente puede informar que FinAndes Demo no ofrece esos "
                 "servicios, según las guías de recargas y de transferencias, pero no orienta sobre cómo realizarlos en otras "
                 "entidades.", "M, D11"),
    ("G05", 4): ("Si las guías disponibles responden solo una parte de la consulta, el asistente responde primero esa parte y "
                 "luego indica qué no puede confirmar. Si no permiten responder con seguridad, explica la limitación, no "
                 "inventa plazos ni condiciones y ofrece contacto con un asesor por la Línea de Atención 24 horas o el chat de "
                 "la app.", "M"),
    ("G07", 2): ("Las transferencias entre cuentas de FinAndes Demo y las interbancarias inmediatas no se pueden cancelar una vez "
                 "confirmadas. Una transferencia interbancaria diferida puede cancelarse en la app, en Transferencias > "
                 "Programadas, mientras figure con estado Programada. Si ya se procesó, el cliente debe pedir la devolución al "
                 "destinatario; FinAndes Demo no puede revertirla sin el consentimiento del destinatario.",
                 "M (sugerencia opcional)"),
    ("G07", 3): ("Si la app muestra un mensaje de error o de rechazo al enviar, la transferencia no salió y el importe no se "
                 "descuenta. Las causas habituales son saldo insuficiente, superar el límite diario de transferencias o datos de "
                 "destino incorrectos. Si el importe sí se descontó y después la entidad de destino rechazó la transferencia, el "
                 "importe vuelve a la cuenta de origen en hasta 2 días hábiles contados desde que la transferencia figura como "
                 "rechazada en la app.", "MJ"),
    ("G07", 8): ("Las transferencias recibidas desde otra cuenta de FinAndes Demo se abonan al instante. Las interbancarias "
                 "inmediatas pueden tardar hasta una hora; las diferidas enviadas en día hábil antes de las 15:00 se abonan el "
                 "mismo día, y las enviadas desde las 15:00, en fin de semana o en feriado, el siguiente día hábil. Si pasado "
                 "ese plazo el abono no aparece, el cliente pide al remitente la constancia con el número de operación y lo "
                 "reporta en Ayuda > Transferencias.", "MJ, D3"),
    ("G07", 9): ("Para pasar dinero desde una cuenta de otra entidad a FinAndes Demo, el cliente hace una transferencia desde esa "
                 "entidad usando el CCI de su cuenta FinAndes Demo. Entre sus propias cuentas de FinAndes Demo, en soles y en "
                 "dólares, puede transferir al instante desde Transferencias > Entre mis cuentas. También puede agregar dinero "
                 "con una tarjeta de débito emitida en Perú desde la app o en efectivo en una agencia.",
                 "coherencia: no remitir sin dar el dato"),
    ("G08", 2): ("Al abrir la cuenta, el cliente recibe al instante una tarjeta virtual. La tarjeta física de débito se solicita "
                 "en la app, en Tarjetas > Solicitar tarjeta física, y se envía a la dirección registrada en Perú. La tarjeta "
                 "física, su renovación y su reposición no tienen costo; solo cada tarjeta adicional cuesta S/ 15.", "M, D6"),
    ("G08", 7): ("El titular puede pedir hasta dos tarjetas adicionales para familiares de 18 años o más, en Tarjetas > Tarjeta "
                 "adicional. Cada tarjeta adicional cuesta S/ 15 y usa el saldo de la cuenta del titular.", "MJ, D4"),
    ("G08", 10): ("La tarjeta de FinAndes Demo pertenece a una red internacional de pagos, Visa o Mastercard, que figura en el "
                  "anverso de la tarjeta y en la app, en Tarjetas > Detalle. El cliente no puede elegir la red al solicitar la "
                  "tarjeta.", "M, D9"),
    ("G09", 2): ("Si la tarjeta no funciona, el cliente revisa en la app que esté activada, que no tenga bloqueo temporal y que no "
                 "haya vencido. Si la tarjeta está dañada, por ejemplo el chip o la banda, solicita una reposición en la app, "
                 "que no tiene costo y llega en 5 a 7 días hábiles; mientras tanto puede usar la tarjeta virtual.", "M, D6"),
    ("G09", 3): ("Un pago puede ser rechazado por saldo insuficiente, por superar el límite diario de compras, por tener "
                 "desactivadas las compras por internet o en el extranjero, o porque el comercio no acepta la red de la "
                 "tarjeta. Estas opciones se revisan en la app, en Tarjetas > Configuración. El límite diario de compras es de "
                 "S/ 5 000 y se puede consultar y reducir en Tarjetas > Límites. Un pago rechazado no genera cargo.", "M, D7"),
    ("G10", 2): ("Si la tarjeta se perdió o fue robada, el cliente la bloquea de inmediato en la app, en Tarjetas > Bloquear "
                 "tarjeta, o llamando a la Línea de Atención 24 horas. Este bloqueo es definitivo. Luego solicita una tarjeta de "
                 "reposición en la app o en una agencia, que no tiene costo y llega en 5 a 7 días hábiles.", "M, D6"),
    ("G10", 6): ("Si en la app aparece un retiro de efectivo que el cliente no hizo, un retiro extraño o no autorizado, o cree que "
                 "alguien sacó dinero de su cuenta, lo trata como fraude: bloquea la tarjeta en la app, en Tarjetas > Bloquear "
                 "tarjeta, o en la Línea de Atención 24 horas, y registra un reclamo en Ayuda > Reclamos > Operación no "
                 "reconocida o en la Línea de Atención 24 horas, dentro de los 30 días calendario siguientes al retiro. "
                 "FinAndes Demo responde en hasta 15 días hábiles. Es distinto de un retiro propio en el que el cajero no "
                 "entregó el dinero, que se reclama como retiro no entregado.", "MJ"),
    ("G10", 7): ("Si aparece un débito automático que el cliente no autorizó, lo cancela en la app, en Pagos > Débitos "
                 "automáticos, para que no se vuelva a cobrar, y registra un reclamo en Ayuda > Reclamos > Operación no "
                 "reconocida dentro de los 30 días calendario siguientes al cobro. FinAndes Demo responde en hasta 15 días "
                 "hábiles.", "M (sugerencia opcional)"),
    ("G11", 8): ("Un cargo adicional o una tarifa adicional pequeña de S/ 1 o US$ 1 en el estado de cuenta suele ser un cargo "
                 "temporal para verificar la tarjeta, que aparece al registrarla en un comercio en línea o en una billetera "
                 "móvil. No es un cobro definitivo y se revierte en hasta 5 días hábiles. Si no se ha revertido después de ese "
                 "plazo, el cliente puede reclamar en Ayuda > Reclamos > Cargo con tarjeta. Si es un cargo que no reconoce, lo "
                 "trata como operación no reconocida: bloquea la tarjeta y reclama en Ayuda > Reclamos > Operación no "
                 "reconocida.", "MJ"),
    ("G12", 2): ("Cada cuenta incluye una tarjeta virtual sin costo, disponible en la app, en Tarjetas > Tarjeta virtual, desde "
                 "el momento de la apertura. Sirve para compras por internet y para pagar con la billetera móvil. Sus datos solo "
                 "se muestran dentro de la app. Cada cuenta tiene una sola tarjeta virtual permanente; si el cliente genera una "
                 "nueva, la anterior se anula. Las tarjetas de un solo uso son aparte y tienen sus propios límites.", "M, D8"),
    ("G12", 5): ("Si la tarjeta virtual no funciona, el cliente revisa que tenga activadas las compras por internet en Tarjetas > "
                 "Configuración, que tenga saldo suficiente y, si es de un solo uso, que no la haya usado antes. Si el comercio "
                 "la sigue rechazando, puede generar una tarjeta virtual nueva en la app, en Tarjetas > Tarjeta virtual; al "
                 "hacerlo, los datos de la anterior quedan anulados. Si era de un solo uso, genera otra en Tarjetas > Tarjeta "
                 "de un solo uso.", "MJ, D8"),
    ("G13", 1): ("Esta guía aplica a las recargas, es decir, a las formas de agregar dinero a la cuenta FinAndes Demo, sus "
                 "costos y límites, y a recargas pendientes, fallidas, revertidas o automáticas. No incluye recargas de saldo "
                 "de celular, que están fuera de la cobertura del asistente.", "M, D11"),
    ("G13", 2): ("El cliente puede recargar su cuenta de tres formas: con una transferencia desde otra entidad usando su CCI, "
                 "que figura en la app en Cuenta > Datos de la cuenta; con una tarjeta de débito emitida en Perú, de otra "
                 "entidad, desde la app, en Cuenta > Agregar dinero; o en efectivo en una agencia. FinAndes Demo no acepta "
                 "cheques.", "MJ"),
    ("G13", 3): ("Recargar con tarjeta de débito significa que, desde la app de FinAndes Demo, el cliente ingresa los datos de "
                 "una tarjeta de débito de otro banco y FinAndes Demo le cobra el importe a esa tarjeta, como un pago con "
                 "tarjeta, para abonarlo en su cuenta. Es distinto de una transferencia, que se inicia desde el banco de origen "
                 "con el CCI. Para recargar con tarjeta se aceptan tarjetas de débito emitidas en Perú a nombre del cliente. No "
                 "se aceptan tarjetas de crédito ni tarjetas emitidas en el extranjero. Una recarga con tarjeta se abona en "
                 "pocos minutos.", "M"),
    ("G13", 5): (f"El cliente puede depositar efectivo en cualquier agencia de FinAndes Demo, {HORARIO}, presentando su "
                 "documento de identidad, y el abono es inmediato. Debe conservar el comprobante; si el depósito no aparece en "
                 "su saldo, lo reporta con ese comprobante en Ayuda > Recargas o en la Línea de Atención 24 horas. FinAndes Demo "
                 "no recibe cheques ni depósitos con cheque, ni en agencias ni en la app: quien tenga un cheque debe cobrarlo en "
                 "la entidad que lo emitió y luego transferir el dinero con su CCI.", "M, D5"),
    ("G13", 8): ("Una recarga con tarjeta suele abonarse en minutos. Si figura como pendiente por más de una hora, el cliente la "
                 "reporta en Ayuda > Recargas indicando la fecha, el importe y los últimos cuatro dígitos de la tarjeta usada. "
                 "Las recargas por transferencia inmediata pueden tardar hasta una hora; las diferidas hechas en día hábil antes "
                 "de las 15:00 se abonan el mismo día, y las hechas desde las 15:00, en fin de semana o en feriado, el siguiente "
                 "día hábil.", "MJ, D3"),
    ("G14", 6): ("Los pagos con tarjeta en otras monedas se convierten con la tasa de cambio de la red internacional del día en "
                 "que la red procesa la operación, que puede ser posterior al día de la compra. Por eso el importe final puede "
                 "diferir del que se vio al pagar. Los pagos en monedas distintas de soles y dólares tienen además una comisión "
                 "de 2.5 % sobre el importe convertido; los pagos en soles o dólares no tienen comisión de FinAndes Demo.",
                 "MJ"),
    ("G14", 7): ("Los retiros de efectivo en un cajero automático del extranjero se convierten con la tasa de cambio de la red "
                 "internacional del día en que la red procesa el retiro, que puede diferir de la que mostró el cajero. A esa "
                 "conversión se suma la tarifa de S/ 15 por retiro en el extranjero y el cargo propio del cajero, si lo hay.",
                 "MJ"),
    ("G15", 2): ("Para abrir una cuenta en FinAndes Demo hay que tener 18 años o más, residir en Perú y tener DNI o carné de "
                 "extranjería vigente. La cuenta se abre desde la app. No se abren cuentas a nombre de menores de edad.",
                 "MJ, D4"),
    ("G15", 6): ("Si la verificación falla, el cliente repite las fotos con buena luz, sin reflejos y con el documento vigente y "
                 "completo; en la selfie no debe usar lentes oscuros ni gorra. Después de tres intentos fallidos, puede "
                 f"completar la verificación en una agencia, {HORARIO}, con su documento.", "M, D5"),
}

NOTA = {  # resumen de la versión para el campo note
    "G01": "no devolvió la tarjeta, reportar y reponer en 001; red aliada (D10); reposición sin costo (D6)",
    "G02": "inicio de las 48 horas y entrega parcial (D1, D2); constancia; número de la Línea",
    "G03": "inmediata sin abono en una hora; corte de las 15:00 (D3); inicio de los 2 días hábiles; número de la Línea",
    "G04": "chat como canal oficial; qué hacer si se compartieron datos; horario de agencias (D5)",
    "G05": "recargas de celular fuera de cobertura (D11); cheques y transferencias con el extranjero; evidencia parcial",
    "G07": "consentimiento del destinatario; plazo de devolución explícito; corte de las 15:00 (D3); formas de agregar dinero",
    "G08": "tarjeta física, renovación y reposición sin costo (D6); 18 años o más (D4); Visa o Mastercard (D9)",
    "G09": "reposición sin costo (D6); límite diario de compras S/ 5 000 (D7)",
    "G10": "reposición sin costo (D6); bloqueo y Línea en retiros no reconocidos; plazos del débito automático",
    "G11": "cargo no reconocido como operación no reconocida (coherente con G10)",
    "G12": "una sola tarjeta virtual permanente; generar otra anula la anterior (D8)",
    "G13": "sin recargas de celular (D11); dónde está el CCI; qué es recargar con tarjeta; horario (D5); plazos (D3)",
    "G14": "comisión de 2.5 % y tarifa de S/ 15 explícitas",
    "G15": "18 años o más (D4); horario de agencias (D5)",
}


def split(text: str) -> tuple[str, str, list[tuple[str, str]]]:
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    front, body = m.group(1), m.group(2)
    parts = re.split(r"^## (.+)$", body, flags=re.M)
    pre = parts[0]
    secs = [(parts[i].strip(), parts[i + 1].strip()) for i in range(1, len(parts), 2)]
    return front, pre, secs


def bump(v: str) -> str:
    return f"v{int(v[1:]) + 1}"


def main(escribir: bool) -> None:
    files = {p.name[:3]: p for p in sorted(CORPUS.glob("G*.md"))}
    by_doc: dict[str, dict[int, tuple[str, str]]] = {}
    for (doc, i), v in CAMBIOS.items():
        by_doc.setdefault(doc, {})[i] = v
    log = ["# Aplicación de la revisión de guías (10B, 12-12-2026)", "",
           "Revisores: José (R2, `Jose.md`) y Marlon (R1, `Marlon.md`). Decisiones D1–D11: sección final de `Marlon.md`.",
           "Origen: M = Marlon, J = José, MJ = coinciden; «sugerencia opcional» = sugerencia de Marlon aprobada al aplicar.", "",
           "| Fragmento (nuevo) | Antes | Origen |", "|---|---|---|"]
    remap = {}
    for doc, cambios in sorted(by_doc.items()):
        src = files[doc]
        front, pre, secs = split(src.read_text(encoding="utf-8"))
        old_v = re.search(r"^version: (v\d+)$", front, re.M).group(1)
        new_v = bump(old_v)
        for i, (title, body) in enumerate(secs, 1):
            remap[f"{doc}-{old_v}-{i:03d}"] = f"{doc}-{new_v}-{i:03d}"
            if i in cambios:
                text, origen = cambios[i]
                assert text != body, (doc, i)
                log.append(f"| {doc}-{new_v}-{i:03d} · {title} | {doc}-{old_v}-{i:03d} | {origen} |")
        new_secs = [(t, cambios[i][0] if i in cambios else b) for i, (t, b) in enumerate(secs, 1)]
        front2 = re.sub(r"^version: v\d+$", f"version: {new_v}", front, flags=re.M)
        front2 = re.sub(r"^approved_on: .*$", f"approved_on: {FECHA}", front2, flags=re.M)
        front2 = re.sub(r"^reviewer: .*$", "reviewer: Jose Saldaña (R2) y Marlon Rivas (R1)", front2, flags=re.M)
        front2 = re.sub(r"^(note: .*)$", lambda m: m.group(1) + f" {new_v} ({FECHA}): revisión de José y Marlon: "
                        f"{NOTA[doc]}; {old_v} en data/archive/corpus/.", front2, flags=re.M)
        stem = re.sub(r"_v\d+$", "", src.stem)
        dst = CORPUS / f"{stem}_{new_v}.md"
        arch = ARCHIVE / (src.name if src.stem.endswith(old_v) or old_v != "v1" else src.name)
        body = pre + "".join(f"## {t}\n{b}\n\n" for t, b in new_secs)
        out = f"---\n{front2}\n---\n{body.rstrip()}\n"
        print(f"{src.name} ({old_v}) -> {dst.name} ({new_v}): {len(cambios)} secciones; archivo -> {arch.relative_to(ROOT)}")
        if escribir:
            assert not arch.exists(), arch
            dst.write_text(out, encoding="utf-8")
            shutil.move(str(src), str(arch))
    log += ["", "Sin cambios: G06 (aprobada por ambos; la corrección de cajeros va en G01, D10).", ""]
    if escribir:
        (CORPUS / "revision_guias" / "aplicacion_10b.md").write_text("\n".join(log) + "\n", encoding="utf-8")
        import json
        (CORPUS / "revision_guias" / "remap_10b.json").write_text(json.dumps(remap, indent=1), encoding="utf-8")
    print(f"{len(remap)} chunk_id remapeados")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--escribir", action="store_true")
    main(ap.parse_args().escribir)
