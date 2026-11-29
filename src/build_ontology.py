"""Ontología de intenciones de IntentAug (BANKING77 + Multi3NLU++ -> familias y guías).

  python src/build_ontology.py

Entradas: data/raw/banking77_es_canonico.csv (de src/fuentes_datos.py), data/corpus/*.md,
data/sources/fuentes_reporte.json (intenciones de Multi3NLU++).
Salidas: data/ontology/intents_map.csv (una fila por intención de BANKING77) y
data/ontology/multi3nlu_map.csv (una fila por intención de Multi3NLU++ banking).

Las secciones se declaran como "Gxx:Título de sección" y se resuelven a chunk_ids reales del corpus;
si un título no existe, el script falla (así la ontología no se desincroniza de las guías).
"""
from __future__ import annotations

import collections
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_corpus_chunks  # noqa: E402

FAMILIAS = ["cajeros_efectivo", "transferencias", "obtencion_tarjeta", "problemas_uso_tarjeta", "seguridad_fraude",
            "pagos_cargos", "tarjetas_virtuales_pago_movil", "recargas", "monedas_tipo_cambio", "cuenta_identidad"]

# intent: (familia, guia_id, [secciones "Gxx:Título"], en_alcance, motivo_si_no)
B77 = {
    # ---- cajeros_efectivo
    "card_swallowed": ("cajeros_efectivo", "G01", ["G01:Qué hacer si el cajero se tragó la tarjeta", "G01:¿Se puede recuperar la tarjeta que se quedó en el cajero?",
                                                  "G01:Cómo reportar la tarjeta retenida en el cajero"]),
    "pending_cash_withdrawal": ("cajeros_efectivo", "G02", ["G02:Retiro de efectivo que aparece como pendiente", "G02:Dónde reclamar un retiro no entregado o incompleto"]),
    "wrong_amount_of_cash_received": ("cajeros_efectivo", "G02", ["G02:El cajero no dio el dinero o dio menos: datos para el reclamo",
                                                                "G02:Dónde reclamar un retiro no entregado o incompleto", "G02:Plazo de respuesta del reclamo por retiro"]),
    "atm_support": ("cajeros_efectivo", "G06", ["G06:Qué cajeros aceptan la tarjeta y dónde retirar efectivo"]),
    "declined_cash_withdrawal": ("cajeros_efectivo", "G06", ["G06:Retiro rechazado en el cajero", "G06:Límite diario de retiro"]),
    "cash_withdrawal_charge": ("cajeros_efectivo", "G06", ["G06:Tarifas por retirar efectivo en Perú", "G06:Tarifas por retirar efectivo en el extranjero"]),
    # ---- transferencias
    "pending_transfer": ("transferencias", "G03", ["G03:Transferencias entre cuentas FinAndes Demo", "G03:Transferencias interbancarias inmediatas",
                                                   "G03:Transferencias interbancarias diferidas", "G03:Canal de reporte"]),
    "transfer_not_received_by_recipient": ("transferencias", "G03", ["G03:Transferencias interbancarias inmediatas", "G03:Transferencias interbancarias diferidas",
                                                                     "G03:Datos para el reporte", "G03:Canal de reporte"]),
    "transfer_timing": ("transferencias", "G03", ["G03:Transferencias entre cuentas FinAndes Demo", "G03:Transferencias interbancarias inmediatas",
                                                  "G03:Transferencias interbancarias diferidas"]),
    "cancel_transfer": ("transferencias", "G07", ["G07:Cancelar una transferencia"]),
    "failed_transfer": ("transferencias", "G07", ["G07:Transferencia que no se pudo enviar", "G03:Transferencias rechazadas"]),
    "declined_transfer": ("transferencias", "G07", ["G07:Transferencia que no se pudo enviar", "G07:Límites de transferencia"]),
    "beneficiary_not_allowed": ("transferencias", "G07", ["G07:Destinatario no permitido"]),
    "transfer_fee_charged": ("transferencias", "G07", ["G07:Comisiones por transferencia"]),
    "receiving_money": ("transferencias", "G07", ["G07:Recibir dinero"]),
    "balance_not_updated_after_bank_transfer": ("transferencias", "G07", ["G07:Dinero recibido que no aparece"]),
    "transfer_into_account": ("transferencias", "G07", ["G07:Pasar dinero a la cuenta", "G13:Formas de recargar"]),
    # ---- obtencion_tarjeta
    "order_physical_card": ("obtencion_tarjeta", "G08", ["G08:Solicitar la tarjeta física", "G08:Plazo de entrega y seguimiento"]),
    "card_delivery_estimate": ("obtencion_tarjeta", "G08", ["G08:Plazo de entrega y seguimiento"]),
    "card_arrival": ("obtencion_tarjeta", "G08", ["G08:Plazo de entrega y seguimiento", "G08:Tarjeta que no llega"]),
    "activate_my_card": ("obtencion_tarjeta", "G08", ["G08:Activar la tarjeta"]),
    "get_physical_card": ("obtencion_tarjeta", "G08", ["G08:PIN de una tarjeta nueva"]),  # en BANKING77 son dudas sobre el PIN de la tarjeta física
    "getting_spare_card": ("obtencion_tarjeta", "G08", ["G08:Tarjeta adicional"]),
    "card_about_to_expire": ("obtencion_tarjeta", "G08", ["G08:Tarjeta por vencer"]),
    "card_linking": ("obtencion_tarjeta", "G08", ["G08:Volver a usar una tarjeta encontrada"]),
    "visa_or_mastercard": ("obtencion_tarjeta", "G08", ["G08:Red de la tarjeta"]),
    # ---- problemas_uso_tarjeta
    "card_not_working": ("problemas_uso_tarjeta", "G09", ["G09:Tarjeta que no funciona"]),
    "declined_card_payment": ("problemas_uso_tarjeta", "G09", ["G09:Pago con tarjeta rechazado"]),
    "contactless_not_working": ("problemas_uso_tarjeta", "G09", ["G09:Pagos sin contacto"]),
    "card_acceptance": ("problemas_uso_tarjeta", "G09", ["G09:Dónde se acepta la tarjeta"]),
    "pin_blocked": ("problemas_uso_tarjeta", "G09", ["G09:PIN bloqueado"]),
    "change_pin": ("problemas_uso_tarjeta", "G09", ["G09:Cambiar el PIN"]),
    # ---- seguridad_fraude
    "lost_or_stolen_card": ("seguridad_fraude", "G10", ["G10:Tarjeta perdida o robada"]),
    "lost_or_stolen_phone": ("seguridad_fraude", "G10", ["G10:Teléfono perdido o robado"]),
    "compromised_card": ("seguridad_fraude", "G10", ["G10:Tarjeta comprometida", "G10:Pago con tarjeta no reconocido"]),
    "card_payment_not_recognised": ("seguridad_fraude", "G10", ["G10:Pago con tarjeta no reconocido"]),
    "cash_withdrawal_not_recognised": ("seguridad_fraude", "G10", ["G10:Retiro de efectivo no reconocido"]),
    "direct_debit_payment_not_recognised": ("seguridad_fraude", "G10", ["G10:Débito automático no reconocido"]),
    # ---- pagos_cargos
    "pending_card_payment": ("pagos_cargos", "G11", ["G11:Pago con tarjeta pendiente"]),
    "reverted_card_payment?": ("pagos_cargos", "G11", ["G11:Pago revertido"]),
    "transaction_charged_twice": ("pagos_cargos", "G11", ["G11:Cobro duplicado"]),
    "request_refund": ("pagos_cargos", "G11", ["G11:Pedir un reembolso"]),
    "Refund_not_showing_up": ("pagos_cargos", "G11", ["G11:Reembolso que no aparece"]),
    "card_payment_fee_charged": ("pagos_cargos", "G11", ["G11:Comisiones por pagos con tarjeta"]),
    "extra_charge_on_statement": ("pagos_cargos", "G11", ["G11:Cargo extra pequeño en el estado de cuenta"]),
    # ---- tarjetas_virtuales_pago_movil
    "getting_virtual_card": ("tarjetas_virtuales_pago_movil", "G12", ["G12:Tarjeta virtual"]),
    "get_disposable_virtual_card": ("tarjetas_virtuales_pago_movil", "G12", ["G12:Tarjeta virtual de un solo uso"]),
    "disposable_card_limits": ("tarjetas_virtuales_pago_movil", "G12", ["G12:Límites de las tarjetas de un solo uso"]),
    "virtual_card_not_working": ("tarjetas_virtuales_pago_movil", "G12", ["G12:Tarjeta virtual que no funciona"]),
    "apple_pay_or_google_pay": ("tarjetas_virtuales_pago_movil", "G12", ["G12:Apple Pay, Google Pay y otras billeteras móviles", "G13:Recargar con Apple Pay, Google Pay o un reloj"]),
    # ---- recargas
    "topping_up_by_card": ("recargas", "G13", ["G13:Formas de recargar", "G13:Recarga con tarjeta de débito"]),
    "top_up_by_cash_or_cheque": ("recargas", "G13", ["G13:Formas de recargar", "G13:Depósito en efectivo o cheque que no aparece"]),
    "balance_not_updated_after_cheque_or_cash_deposit": ("recargas", "G13", ["G13:Depósito en efectivo o cheque que no aparece"]),
    "top_up_by_card_charge": ("recargas", "G13", ["G13:Costos de recarga"]),
    "top_up_by_bank_transfer_charge": ("recargas", "G13", ["G13:Costos de recarga"]),
    "top_up_limits": ("recargas", "G13", ["G13:Límites de recarga"]),
    "pending_top_up": ("recargas", "G13", ["G13:Recarga pendiente"]),
    "top_up_failed": ("recargas", "G13", ["G13:Recarga fallida"]),
    "top_up_reverted": ("recargas", "G13", ["G13:Recarga revertida"]),
    "automatic_top_up": ("recargas", "G13", ["G13:Recarga automática"]),
    "supported_cards_and_currencies": ("recargas", "G13", ["G13:Recarga con tarjeta de débito", "G14:Monedas disponibles"]),
    "verify_top_up": ("recargas", "G05", ["G05:Temas fuera de cobertura"], "no",
                      "Código de verificación de la «tarjeta de recarga» del producto británico original: no tiene equivalente en "
                      "FinAndes Demo y obligaría a hablar de códigos de verificación, que el asistente nunca pide (regla 7). Se trata "
                      "como fuera de cobertura (G05-v2) y se deriva a un asesor."),
    # ---- monedas_tipo_cambio
    "exchange_rate": ("monedas_tipo_cambio", "G14", ["G14:Tipo de cambio o tasa de cambio", "G14:Cambiar soles y dólares en la app"]),
    "exchange_charge": ("monedas_tipo_cambio", "G14", ["G14:Costo del cambio de moneda"]),
    "exchange_via_app": ("monedas_tipo_cambio", "G14", ["G14:Cambiar soles y dólares en la app"]),
    "fiat_currency_support": ("monedas_tipo_cambio", "G14", ["G14:Monedas disponibles"]),
    "card_payment_wrong_exchange_rate": ("monedas_tipo_cambio", "G14", ["G14:Pagos con tarjeta en otras monedas: tasa de cambio",
                                                                         "G14:Reclamar el tipo de cambio aplicado"]),
    "wrong_exchange_rate_for_cash_withdrawal": ("monedas_tipo_cambio", "G14", ["G14:Retiros en cajeros del extranjero: tasa de cambio",
                                                                                "G14:Reclamar el tipo de cambio aplicado",
                                                                                "G06:Tarifas por retirar efectivo en el extranjero"]),
    # ---- cuenta_identidad
    "age_limit": ("cuenta_identidad", "G15", ["G15:Requisitos para abrir una cuenta"]),
    "country_support": ("cuenta_identidad", "G15", ["G15:Vivir fuera de Perú: abrir cuenta y obtener tarjeta", "G15:Requisitos para abrir una cuenta"]),
    "verify_my_identity": ("cuenta_identidad", "G15", ["G15:Verificar la identidad"]),
    "why_verify_identity": ("cuenta_identidad", "G15", ["G15:Por qué se verifica la identidad"]),
    "unable_to_verify_identity": ("cuenta_identidad", "G15", ["G15:Problemas para verificar la identidad"]),
    "verify_source_of_funds": ("cuenta_identidad", "G15", ["G15:Origen de fondos"]),
    "edit_personal_details": ("cuenta_identidad", "G15", ["G15:Actualizar datos personales"]),
    "passcode_forgotten": ("cuenta_identidad", "G15", ["G15:Clave de la app olvidada"]),
    "terminate_account": ("cuenta_identidad", "G15", ["G15:Cerrar la cuenta"]),
}

# Multi3NLU++ (banking): intención -> (tipo, familia o "fuera_de_cobertura" o "-", nota)
M3 = {
    "withdrawal": ("dominio", "cajeros_efectivo", ""),
    "transfer_payment_deposit": ("dominio", "transferencias", "también pagos (pagos_cargos) y depósitos (recargas) según la frase"),
    "standing_order": ("dominio", "transferencias", "orden de pago periódica; FinAndes Demo solo tiene transferencias diferidas programadas"),
    "card": ("dominio", "obtencion_tarjeta", "genérica de tarjeta: obtención o uso según el modificador"),
    "debit": ("dominio", "obtencion_tarjeta", "tarjeta de débito"),
    "arrival": ("dominio", "obtencion_tarjeta", "llegada de tarjeta o de dinero; con transfer_* va a transferencias"),
    "pin": ("dominio", "problemas_uso_tarjeta", ""),
    "contactless": ("dominio", "problemas_uso_tarjeta", ""),
    "lost_stolen": ("dominio", "seguridad_fraude", ""),
    "refund": ("dominio", "pagos_cargos", ""),
    "direct_debit": ("dominio", "pagos_cargos", "débito automático; si no se reconoce, seguridad_fraude"),
    "fees_interests": ("dominio", "pagos_cargos", "comisiones sí; intereses de créditos/ahorros fuera de cobertura"),
    "limits": ("dominio", "cajeros_efectivo", "límites de retiro, transferencia o recarga según la frase"),
    "international": ("dominio", "monedas_tipo_cambio", "pagos/retiros en el extranjero; transferencias internacionales fuera de cobertura"),
    "account": ("dominio", "cuenta_identidad", ""),
    "current": ("dominio", "cuenta_identidad", "cuenta corriente/de uso diario"),
    "balance": ("dominio", "fuera_de_cobertura", "consultar el saldo exige acceso a la cuenta; el asistente no consulta saldos (G05-v2)"),
    "savings": ("dominio", "fuera_de_cobertura", "productos de ahorro/depósitos a plazo"),
    "loan": ("dominio", "fuera_de_cobertura", "préstamos"),
    "mortgage": ("dominio", "fuera_de_cobertura", "hipotecas"),
    "overdraft": ("dominio", "fuera_de_cobertura", "sobregiros"),
    "credit": ("dominio", "fuera_de_cobertura", "tarjetas de crédito nuevas / crédito"),
    "cheque": ("dominio", "fuera_de_cobertura", "FinAndes Demo no opera con cheques"),
    "business": ("dominio", "fuera_de_cobertura", "cuentas para empresas"),
    "appointment": ("dominio", "transversal_G04", "cita con asesor: atención humana (G04)"),
    "handoff": ("acto_dialogo", "transversal_G04", "pedir hablar con una persona (G04 Atención humana)"),
}
GENERIC = ["request_info", "wrong_notworking_notshowing", "make_open_apply_setup_get_activate", "how_much", "more_higher_after",
           "change", "cancel_close_leave_freeze", "less_lower_before", "new", "existing", "how", "why", "when", "how_long", "dont_know"]
DIALOG = ["affirm", "deny", "thank", "greet", "acknowledge", "end_call", "repeat"]


def main():
    chunks = load_corpus_chunks()
    by_title = {(c["document_id"], c["section"]): c["chunk_id"] for c in chunks}
    canon = list(csv.DictReader(open(ROOT / "data" / "raw" / "banking77_es_canonico.csv", encoding="utf-8")))
    n = collections.Counter((r["intent"], r["split"]) for r in canon)
    intents = sorted({r["intent"] for r in canon})
    missing = sorted(set(intents) - set(B77)) + sorted(set(B77) - set(intents))
    assert not missing, f"intenciones sin mapear o inexistentes: {missing}"
    out = ROOT / "data" / "ontology"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for it in intents:
        fam, guide, secs, *rest = B77[it]
        alc = rest[0] if rest else "sí"
        motivo = rest[1] if len(rest) > 1 else ""
        assert fam in FAMILIAS, fam
        ids = []
        for s in secs:
            d, t = s.split(":", 1)
            if (d, t) not in by_title:
                raise SystemExit(f"{it}: sección inexistente {s}")
            ids.append(by_title[(d, t)])
        if alc == "sí":
            assert ids and any(i.startswith(guide) for i in ids), it
        rows.append({"intent": it, "familia": fam, "guia_id": guide, "secciones": ";".join(ids), "en_alcance": alc,
                     "motivo_si_no": motivo, "n_train": n[(it, "train")], "n_test": n[(it, "test")]})
    with open(out / "intents_map.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (FAMILIAS.index(r["familia"]), r["guia_id"], r["intent"])))

    rep = json.loads((ROOT / "data" / "sources" / "fuentes_reporte.json").read_text(encoding="utf-8"))["multi3nlu"]["intenciones"]
    m3rows = []
    for it, cnt in rep.items():
        if it in M3:
            tipo, fam, nota = M3[it]
        elif it in GENERIC:
            tipo, fam, nota = "modificador_generico", "-", "se combina con una intención de dominio; no tiene familia propia"
        elif it in DIALOG:
            tipo, fam, nota = "acto_dialogo", "-", "acto conversacional; no requiere guía"
        else:
            raise SystemExit(f"Multi3NLU++ sin mapear: {it}")
        m3rows.append({"intent": it, "tipo": tipo, "familia": fam, "nota": nota, "n_frases_es": cnt})
    with open(out / "multi3nlu_map.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(m3rows[0]))
        w.writeheader()
        w.writerows(m3rows)

    # cobertura: cada sección del corpus usada por al menos una intención (informativo)
    used = {i for r in rows for i in r["secciones"].split(";") if i}
    unused = [c["chunk_id"] + " " + c["section"] for c in chunks if c["chunk_id"] not in used]
    fam = collections.defaultdict(lambda: {"intenciones": 0, "en_alcance": 0, "guias": set(), "n_train": 0, "n_test": 0})
    for r in rows:
        f_ = fam[r["familia"]]
        f_["intenciones"] += 1
        f_["en_alcance"] += r["en_alcance"] == "sí"
        if r["guia_id"]:
            f_["guias"].add(r["guia_id"])
        f_["n_train"] += r["n_train"]
        f_["n_test"] += r["n_test"]
    print(f"{len(rows)} intenciones BANKING77 -> {out / 'intents_map.csv'}; fuera de alcance: "
          f"{[r['intent'] for r in rows if r['en_alcance'] != 'sí']}")
    for k in FAMILIAS:
        v = fam[k]
        print(f"  {k:30s} {v['intenciones']:2d} int. ({v['en_alcance']} en alcance) guías {sorted(v['guias'])} train {v['n_train']} test {v['n_test']}")
    print(f"{len(m3rows)} intenciones Multi3NLU++ -> multi3nlu_map.csv; secciones del corpus sin intención asignada: {unused}")


if __name__ == "__main__":
    main()
