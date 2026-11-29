"""Mapeo heurístico de etiquetas Multi3NLU++ (banking) a intenciones de BANKING77 / fuera de cobertura.

Las etiquetas de Multi3NLU++ son composicionales (dominio + modificadores: p. ej. card + lost_stolen = una sola
incidencia, «tarjeta perdida»). Esta función devuelve la lista de *incidencias* (intenciones BANKING77) que describe
la frase, y si toca un tema fuera de cobertura. Es una heurística: cada registro derivado lleva mapeo_heuristico=True
y debe confirmarse en la revisión humana.
"""
from __future__ import annotations

FUERA = {"loan", "mortgage", "overdraft", "savings", "credit", "business", "balance"}
DIALOGO = {"affirm", "deny", "acknowledge", "thank", "greet", "end_call", "repeat"}


def m3_to_b77(labels: list[str]) -> tuple[list[str], list[str]]:
    """-> (intenciones BANKING77 en orden de aparición, temas fuera de cobertura)."""
    L = set(labels)
    out: list[str] = []
    fuera = sorted(L & FUERA)
    if "cheque" in L:
        fuera.append("cheque")
    tr = "transfer_payment_deposit" in L
    card = bool(L & {"card", "debit"})
    wrong = "wrong_notworking_notshowing" in L
    if tr and "international" in L and "withdrawal" not in L:
        fuera.append("transferencia_internacional")

    def add(i):
        if i not in out:
            out.append(i)

    if "lost_stolen" in L:
        add("lost_or_stolen_card")
    if "pin" in L:
        if "account" in L:
            add("passcode_forgotten")
        elif "change" in L:
            add("change_pin")
        elif wrong:
            add("pin_blocked")
        else:
            add("get_physical_card")  # «¿cuál es / olvidé mi PIN?» -> PIN de una tarjeta nueva (G08)
    if "arrival" in L and card and not tr:
        add("card_arrival")
    if card and L & {"new", "make_open_apply_setup_get_activate"} and not L & {"lost_stolen", "pin", "contactless", "withdrawal"} \
            and not tr and "credit" not in L:
        add("order_physical_card")
    if "contactless" in L:
        add("contactless_not_working")
    if "withdrawal" in L:
        if "fees_interests" in L:
            add("cash_withdrawal_charge")
        elif wrong or "limits" in L:
            add("declined_cash_withdrawal")
        elif tr and "contactless" not in L:
            add("pending_cash_withdrawal")
        elif "international" in L:
            add("declined_cash_withdrawal")
        elif "contactless" not in L:
            add("atm_support")
    if tr and "withdrawal" not in L and "international" not in L and not fuera:
        if "fees_interests" in L:
            add("transfer_fee_charged")
        elif "cancel_close_leave_freeze" in L:
            add("cancel_transfer")
        elif "limits" in L:
            add("declined_transfer")
        elif card and wrong and "contactless" not in L:
            add("declined_card_payment")
        elif wrong and not card and "refund" not in L and "contactless" not in L:
            add("failed_transfer")
        elif L & {"when", "how_long", "arrival"} and not card:
            add("transfer_timing")
    if "refund" in L:
        add("Refund_not_showing_up" if wrong else "request_refund")
    if "direct_debit" in L and (wrong or "why" in L):
        add("direct_debit_payment_not_recognised")
    if "standing_order" in L and "cancel_close_leave_freeze" in L:
        add("cancel_transfer")
    if "account" in L and not fuera and "pin" not in L:
        if "cancel_close_leave_freeze" in L and not card:
            add("terminate_account")
        elif "make_open_apply_setup_get_activate" in L and not tr and not card:
            add("age_limit")  # requisitos para abrir una cuenta (G15)
        elif "change" in L and not tr:
            add("edit_personal_details")
    if card and "cancel_close_leave_freeze" in L and "lost_stolen" not in L and "contactless" not in L and "account" not in L:
        add("compromised_card")
    if card and wrong and not tr and not L & {"contactless", "withdrawal", "pin", "lost_stolen"}:
        add("card_not_working")
    if "fees_interests" in L and "international" in L and not tr and "withdrawal" not in L:
        add("exchange_charge")
    return out, fuera
