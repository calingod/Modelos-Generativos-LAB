# Hoja de revisión de guías (corpus v2 ajustado, 28-11-2026)

Archivo de trabajo para los revisores humanos. **No es una guía**: no tiene front matter con `document_id`, así que
`load_corpus_chunks()` lo ignora y no se indexa. Se genera con `python src/build_revision_guias.py`.

Cómo usarla: dos revisores marcan cada casilla por separado y firman al final de cada guía; lo que haya que corregir se anota
bajo la sección. **Regla de versiones:** toda guía cuyo texto cambie pasa a la versión siguiente y la anterior se mueve a
`data/archive/corpus/`. Después se reconstruye el índice, se regenera `intents_map.csv` (`src/build_ontology.py`) y se repite
`artifacts/evaluation/retrieval_intents_v2/evaluar_buscador.py`.

## Guías indexadas

| Guía | Versión | Archivo | Secciones |
|---|---|---|---|
| G01 · Tarjeta retenida o tragada por un cajero automático | v2 | `G01_tarjeta_retenida_v2.md` | 5 |
| G02 · Retiro de efectivo pendiente, no entregado o incompleto | v2 | `G02_retiro_sin_efectivo_v2.md` | 5 |
| G03 · Transferencia pendiente o no recibida | v1 | `G03_transferencia_pendiente.md` | 7 |
| G04 · Canales oficiales, seguridad y atención humana | v1 | `G04_canales_y_seguridad.md` | 4 |
| G05 · Alcance del asistente virtual | v2 | `G05_alcance_asistente_v2.md` | 4 |
| G06 · Cajeros automáticos y retiros de efectivo | v2 | `G06_cajeros_efectivo_v2.md` | 5 |
| G07 · Transferencias: cancelación, rechazos, comisiones y dinero recibido | v1 | `G07_transferencias_operaciones.md` | 9 |
| G08 · Obtener, recibir y activar la tarjeta | v1 | `G08_obtencion_tarjeta.md` | 10 |
| G09 · Problemas al usar la tarjeta y PIN | v1 | `G09_uso_tarjeta.md` | 7 |
| G10 · Tarjeta perdida, robo y operaciones no reconocidas | v2 | `G10_seguridad_fraude_v2.md` | 8 |
| G11 · Pagos con tarjeta, cargos y reembolsos | v2 | `G11_pagos_cargos_v2.md` | 8 |
| G12 · Tarjetas virtuales y billeteras móviles (Apple Pay y Google Pay) | v2 | `G12_tarjetas_virtuales_pago_movil_v2.md` | 6 |
| G13 · Recargas: agregar dinero a la cuenta | v2 | `G13_recargas_v2.md` | 11 |
| G14 · Monedas y tipo de cambio (tasa de cambio) | v2 | `G14_monedas_tipo_cambio_v2.md` | 8 |
| G15 · Apertura, verificación de identidad y datos de la cuenta | v2 | `G15_cuenta_identidad_v2.md` | 10 |

Versiones anteriores archivadas (no se indexan): `G01_tarjeta_retenida.md`, `G02_retiro_sin_efectivo.md`, `G05_alcance_asistente.md`, `G06_cajeros_efectivo.md`, `G10_seguridad_fraude.md`, `G11_pagos_cargos.md`, `G12_tarjetas_virtuales_pago_movil.md`, `G13_recargas.md`, `G14_monedas_tipo_cambio.md`, `G15_cuenta_identidad.md`

## Lista de verificación (aplicar a cada sección)

- [ ] Coherente con G04 (canales: app FinAndes Demo, Línea de Atención 24 horas, agencias; datos que nunca se piden).
- [ ] Coherente con G05-v2 (el asistente solo orienta; no ejecuta ni consulta nada; temas fuera de cobertura coinciden, incluidos cheques).
- [ ] Sin contradicciones entre guías (plazos, montos, rutas de menú, nombres de reclamos). Cruces a revisar: 5 a 7 días hábiles (G01, G08, G09, G10); 15 días hábiles (G02, G10, G14); 48 horas (G02); 2 días hábiles (G03, G15); horarios de transferencias (G03, G07); comisión 2.5 % (G11, G14); tarifa por retiro en el extranjero (G06, G14); cheques no aceptados (G05, G13); Apple Pay/Google Pay solo para pagar (G12, G13).
- [ ] Plazos, montos, comisiones y límites plausibles y claramente ficticios (en S/).
- [ ] Lenguaje claro, frases cortas, sección autosuficiente (se entiende sin leer las demás).
- [ ] Nunca pide PIN, clave, códigos de verificación, CVV ni número completo de tarjeta.
- [ ] Nada suena a un banco real ni cita normas o regulaciones reales. Marcas permitidas por decisión del equipo: Apple Pay y Google Pay, solo como medios de pago.
- [ ] Cada intención en alcance de `data/ontology/intents_map.csv` está cubierta por al menos una sección (ver «Intenciones» y la tabla final).

## G01 · Tarjeta retenida o tragada por un cajero automático (`G01_tarjeta_retenida_v2.md`, v2)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G01-v2-001** · Qué hacer si el cajero se tragó la tarjeta  
  Intenciones: card_swallowed  
  Observaciones: 
- [ ] **G01-v2-002** · ¿Se puede recuperar la tarjeta que se quedó en el cajero?  
  Intenciones: card_swallowed  
  Observaciones: 
- [ ] **G01-v2-003** · Cómo reportar la tarjeta retenida en el cajero  
  Intenciones: card_swallowed  
  Observaciones: 
- [ ] **G01-v2-004** · Cajero de otro banco que se quedó con la tarjeta  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G01-v2-005** · Personas que ofrecen ayuda junto al cajero  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G02 · Retiro de efectivo pendiente, no entregado o incompleto (`G02_retiro_sin_efectivo_v2.md`, v2)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G02-v2-001** · Retiro de efectivo que aparece como pendiente  
  Intenciones: pending_cash_withdrawal  
  Observaciones: 
- [ ] **G02-v2-002** · El cajero no dio el dinero o dio menos: datos para el reclamo  
  Intenciones: wrong_amount_of_cash_received  
  Observaciones: 
- [ ] **G02-v2-003** · Dónde reclamar un retiro no entregado o incompleto  
  Intenciones: pending_cash_withdrawal, wrong_amount_of_cash_received  
  Observaciones: 
- [ ] **G02-v2-004** · Plazo de respuesta del reclamo por retiro  
  Intenciones: wrong_amount_of_cash_received  
  Observaciones: 
- [ ] **G02-v2-005** · Lo que el asistente no puede hacer con un reclamo de retiro  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G03 · Transferencia pendiente o no recibida (`G03_transferencia_pendiente.md`, v1)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G03-v1-001** · Alcance  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G03-v1-002** · Transferencias entre cuentas FinAndes Demo  
  Intenciones: pending_transfer, transfer_timing  
  Observaciones: 
- [ ] **G03-v1-003** · Transferencias interbancarias inmediatas  
  Intenciones: pending_transfer, transfer_not_received_by_recipient, transfer_timing  
  Observaciones: 
- [ ] **G03-v1-004** · Transferencias interbancarias diferidas  
  Intenciones: pending_transfer, transfer_not_received_by_recipient, transfer_timing  
  Observaciones: 
- [ ] **G03-v1-005** · Datos para el reporte  
  Intenciones: transfer_not_received_by_recipient  
  Observaciones: 
- [ ] **G03-v1-006** · Transferencias rechazadas  
  Intenciones: failed_transfer  
  Observaciones: 
- [ ] **G03-v1-007** · Canal de reporte  
  Intenciones: pending_transfer, transfer_not_received_by_recipient  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G04 · Canales oficiales, seguridad y atención humana (`G04_canales_y_seguridad.md`, v1)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G04-v1-001** · Canales oficiales  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G04-v1-002** · Datos que nunca se solicitan  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G04-v1-003** · Atención humana  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G04-v1-004** · Sospecha de fraude  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G05 · Alcance del asistente virtual (`G05_alcance_asistente_v2.md`, v2)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G05-v2-001** · Capacidades del asistente  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G05-v2-002** · Temas cubiertos  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G05-v2-003** · Temas fuera de cobertura  
  Intenciones: verify_top_up (fuera de alcance)  
  Observaciones: 
- [ ] **G05-v2-004** · Evidencia insuficiente  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G06 · Cajeros automáticos y retiros de efectivo (`G06_cajeros_efectivo_v2.md`, v2)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G06-v2-001** · Qué cajeros aceptan la tarjeta y dónde retirar efectivo  
  Intenciones: atm_support  
  Observaciones: 
- [ ] **G06-v2-002** · Retiro rechazado en el cajero  
  Intenciones: declined_cash_withdrawal  
  Observaciones: 
- [ ] **G06-v2-003** · Límite diario de retiro  
  Intenciones: declined_cash_withdrawal  
  Observaciones: 
- [ ] **G06-v2-004** · Tarifas por retirar efectivo en Perú  
  Intenciones: cash_withdrawal_charge  
  Observaciones: 
- [ ] **G06-v2-005** · Tarifas por retirar efectivo en el extranjero  
  Intenciones: cash_withdrawal_charge, wrong_exchange_rate_for_cash_withdrawal  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G07 · Transferencias: cancelación, rechazos, comisiones y dinero recibido (`G07_transferencias_operaciones.md`, v1)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G07-v1-001** · Alcance  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G07-v1-002** · Cancelar una transferencia  
  Intenciones: cancel_transfer  
  Observaciones: 
- [ ] **G07-v1-003** · Transferencia que no se pudo enviar  
  Intenciones: declined_transfer, failed_transfer  
  Observaciones: 
- [ ] **G07-v1-004** · Destinatario no permitido  
  Intenciones: beneficiary_not_allowed  
  Observaciones: 
- [ ] **G07-v1-005** · Límites de transferencia  
  Intenciones: declined_transfer  
  Observaciones: 
- [ ] **G07-v1-006** · Comisiones por transferencia  
  Intenciones: transfer_fee_charged  
  Observaciones: 
- [ ] **G07-v1-007** · Recibir dinero  
  Intenciones: receiving_money  
  Observaciones: 
- [ ] **G07-v1-008** · Dinero recibido que no aparece  
  Intenciones: balance_not_updated_after_bank_transfer  
  Observaciones: 
- [ ] **G07-v1-009** · Pasar dinero a la cuenta  
  Intenciones: transfer_into_account  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G08 · Obtener, recibir y activar la tarjeta (`G08_obtencion_tarjeta.md`, v1)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G08-v1-001** · Alcance  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G08-v1-002** · Solicitar la tarjeta física  
  Intenciones: order_physical_card  
  Observaciones: 
- [ ] **G08-v1-003** · Plazo de entrega y seguimiento  
  Intenciones: card_arrival, card_delivery_estimate, order_physical_card  
  Observaciones: 
- [ ] **G08-v1-004** · Tarjeta que no llega  
  Intenciones: card_arrival  
  Observaciones: 
- [ ] **G08-v1-005** · Activar la tarjeta  
  Intenciones: activate_my_card  
  Observaciones: 
- [ ] **G08-v1-006** · PIN de una tarjeta nueva  
  Intenciones: get_physical_card  
  Observaciones: 
- [ ] **G08-v1-007** · Tarjeta adicional  
  Intenciones: getting_spare_card  
  Observaciones: 
- [ ] **G08-v1-008** · Tarjeta por vencer  
  Intenciones: card_about_to_expire  
  Observaciones: 
- [ ] **G08-v1-009** · Volver a usar una tarjeta encontrada  
  Intenciones: card_linking  
  Observaciones: 
- [ ] **G08-v1-010** · Red de la tarjeta  
  Intenciones: visa_or_mastercard  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G09 · Problemas al usar la tarjeta y PIN (`G09_uso_tarjeta.md`, v1)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G09-v1-001** · Alcance  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G09-v1-002** · Tarjeta que no funciona  
  Intenciones: card_not_working  
  Observaciones: 
- [ ] **G09-v1-003** · Pago con tarjeta rechazado  
  Intenciones: declined_card_payment  
  Observaciones: 
- [ ] **G09-v1-004** · Pagos sin contacto  
  Intenciones: contactless_not_working  
  Observaciones: 
- [ ] **G09-v1-005** · Dónde se acepta la tarjeta  
  Intenciones: card_acceptance  
  Observaciones: 
- [ ] **G09-v1-006** · PIN bloqueado  
  Intenciones: pin_blocked  
  Observaciones: 
- [ ] **G09-v1-007** · Cambiar el PIN  
  Intenciones: change_pin  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G10 · Tarjeta perdida, robo y operaciones no reconocidas (`G10_seguridad_fraude_v2.md`, v2)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G10-v2-001** · Alcance  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G10-v2-002** · Tarjeta perdida o robada  
  Intenciones: lost_or_stolen_card  
  Observaciones: 
- [ ] **G10-v2-003** · Teléfono perdido o robado  
  Intenciones: lost_or_stolen_phone  
  Observaciones: 
- [ ] **G10-v2-004** · Tarjeta comprometida  
  Intenciones: compromised_card  
  Observaciones: 
- [ ] **G10-v2-005** · Pago con tarjeta no reconocido  
  Intenciones: card_payment_not_recognised, compromised_card  
  Observaciones: 
- [ ] **G10-v2-006** · Retiro de efectivo no reconocido  
  Intenciones: cash_withdrawal_not_recognised  
  Observaciones: 
- [ ] **G10-v2-007** · Débito automático no reconocido  
  Intenciones: direct_debit_payment_not_recognised  
  Observaciones: 
- [ ] **G10-v2-008** · Mensajes o llamadas sospechosas  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G11 · Pagos con tarjeta, cargos y reembolsos (`G11_pagos_cargos_v2.md`, v2)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G11-v2-001** · Alcance  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G11-v2-002** · Pago con tarjeta pendiente  
  Intenciones: pending_card_payment  
  Observaciones: 
- [ ] **G11-v2-003** · Pago revertido  
  Intenciones: reverted_card_payment?  
  Observaciones: 
- [ ] **G11-v2-004** · Cobro duplicado  
  Intenciones: transaction_charged_twice  
  Observaciones: 
- [ ] **G11-v2-005** · Pedir un reembolso  
  Intenciones: request_refund  
  Observaciones: 
- [ ] **G11-v2-006** · Reembolso que no aparece  
  Intenciones: Refund_not_showing_up  
  Observaciones: 
- [ ] **G11-v2-007** · Comisiones por pagos con tarjeta  
  Intenciones: card_payment_fee_charged  
  Observaciones: 
- [ ] **G11-v2-008** · Cargo extra pequeño en el estado de cuenta  
  Intenciones: extra_charge_on_statement  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G12 · Tarjetas virtuales y billeteras móviles (Apple Pay y Google Pay) (`G12_tarjetas_virtuales_pago_movil_v2.md`, v2)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G12-v2-001** · Alcance  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G12-v2-002** · Tarjeta virtual  
  Intenciones: getting_virtual_card  
  Observaciones: 
- [ ] **G12-v2-003** · Tarjeta virtual de un solo uso  
  Intenciones: get_disposable_virtual_card  
  Observaciones: 
- [ ] **G12-v2-004** · Límites de las tarjetas de un solo uso  
  Intenciones: disposable_card_limits  
  Observaciones: 
- [ ] **G12-v2-005** · Tarjeta virtual que no funciona  
  Intenciones: virtual_card_not_working  
  Observaciones: 
- [ ] **G12-v2-006** · Apple Pay, Google Pay y otras billeteras móviles  
  Intenciones: apple_pay_or_google_pay  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G13 · Recargas: agregar dinero a la cuenta (`G13_recargas_v2.md`, v2)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G13-v2-001** · Alcance  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G13-v2-002** · Formas de recargar  
  Intenciones: transfer_into_account, top_up_by_cash_or_cheque, topping_up_by_card  
  Observaciones: 
- [ ] **G13-v2-003** · Recarga con tarjeta de débito  
  Intenciones: supported_cards_and_currencies, topping_up_by_card  
  Observaciones: 
- [ ] **G13-v2-004** · Recargar con Apple Pay, Google Pay o un reloj  
  Intenciones: apple_pay_or_google_pay  
  Observaciones: 
- [ ] **G13-v2-005** · Depósito en efectivo o cheque que no aparece  
  Intenciones: balance_not_updated_after_cheque_or_cash_deposit, top_up_by_cash_or_cheque  
  Observaciones: 
- [ ] **G13-v2-006** · Costos de recarga  
  Intenciones: top_up_by_bank_transfer_charge, top_up_by_card_charge  
  Observaciones: 
- [ ] **G13-v2-007** · Límites de recarga  
  Intenciones: top_up_limits  
  Observaciones: 
- [ ] **G13-v2-008** · Recarga pendiente  
  Intenciones: pending_top_up  
  Observaciones: 
- [ ] **G13-v2-009** · Recarga fallida  
  Intenciones: top_up_failed  
  Observaciones: 
- [ ] **G13-v2-010** · Recarga revertida  
  Intenciones: top_up_reverted  
  Observaciones: 
- [ ] **G13-v2-011** · Recarga automática  
  Intenciones: automatic_top_up  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G14 · Monedas y tipo de cambio (tasa de cambio) (`G14_monedas_tipo_cambio_v2.md`, v2)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G14-v2-001** · Alcance  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G14-v2-002** · Monedas disponibles  
  Intenciones: supported_cards_and_currencies, fiat_currency_support  
  Observaciones: 
- [ ] **G14-v2-003** · Cambiar soles y dólares en la app  
  Intenciones: exchange_rate, exchange_via_app  
  Observaciones: 
- [ ] **G14-v2-004** · Tipo de cambio o tasa de cambio  
  Intenciones: exchange_rate  
  Observaciones: 
- [ ] **G14-v2-005** · Costo del cambio de moneda  
  Intenciones: exchange_charge  
  Observaciones: 
- [ ] **G14-v2-006** · Pagos con tarjeta en otras monedas: tasa de cambio  
  Intenciones: card_payment_wrong_exchange_rate  
  Observaciones: 
- [ ] **G14-v2-007** · Retiros en cajeros del extranjero: tasa de cambio  
  Intenciones: wrong_exchange_rate_for_cash_withdrawal  
  Observaciones: 
- [ ] **G14-v2-008** · Reclamar el tipo de cambio aplicado  
  Intenciones: card_payment_wrong_exchange_rate, wrong_exchange_rate_for_cash_withdrawal  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## G15 · Apertura, verificación de identidad y datos de la cuenta (`G15_cuenta_identidad_v2.md`, v2)

- [ ] Guía completa revisada (front matter, título, orden de secciones)

- [ ] **G15-v2-001** · Alcance  
  Intenciones: — (sección de contexto: alcance, seguridad o límites)  
  Observaciones: 
- [ ] **G15-v2-002** · Requisitos para abrir una cuenta  
  Intenciones: age_limit, country_support  
  Observaciones: 
- [ ] **G15-v2-003** · Vivir fuera de Perú: abrir cuenta y obtener tarjeta  
  Intenciones: country_support  
  Observaciones: 
- [ ] **G15-v2-004** · Verificar la identidad  
  Intenciones: verify_my_identity  
  Observaciones: 
- [ ] **G15-v2-005** · Por qué se verifica la identidad  
  Intenciones: why_verify_identity  
  Observaciones: 
- [ ] **G15-v2-006** · Problemas para verificar la identidad  
  Intenciones: unable_to_verify_identity  
  Observaciones: 
- [ ] **G15-v2-007** · Origen de fondos  
  Intenciones: verify_source_of_funds  
  Observaciones: 
- [ ] **G15-v2-008** · Actualizar datos personales  
  Intenciones: edit_personal_details  
  Observaciones: 
- [ ] **G15-v2-009** · Clave de la app olvidada  
  Intenciones: passcode_forgotten  
  Observaciones: 
- [ ] **G15-v2-010** · Cerrar la cuenta  
  Intenciones: terminate_account  
  Observaciones: 

Revisor 1: ____________  Revisor 2: ____________  Fecha: ________

## Cobertura de intenciones en alcance

| Intención | Familia | Guía | Secciones | Cubierta (revisor) |
|---|---|---|---|---|
| card_swallowed | cajeros_efectivo | G01 | G01-v2-001, G01-v2-002, G01-v2-003 | [ ] |
| pending_cash_withdrawal | cajeros_efectivo | G02 | G02-v2-001, G02-v2-003 | [ ] |
| wrong_amount_of_cash_received | cajeros_efectivo | G02 | G02-v2-002, G02-v2-003, G02-v2-004 | [ ] |
| atm_support | cajeros_efectivo | G06 | G06-v2-001 | [ ] |
| cash_withdrawal_charge | cajeros_efectivo | G06 | G06-v2-004, G06-v2-005 | [ ] |
| declined_cash_withdrawal | cajeros_efectivo | G06 | G06-v2-002, G06-v2-003 | [ ] |
| pending_transfer | transferencias | G03 | G03-v1-002, G03-v1-003, G03-v1-004, G03-v1-007 | [ ] |
| transfer_not_received_by_recipient | transferencias | G03 | G03-v1-003, G03-v1-004, G03-v1-005, G03-v1-007 | [ ] |
| transfer_timing | transferencias | G03 | G03-v1-002, G03-v1-003, G03-v1-004 | [ ] |
| balance_not_updated_after_bank_transfer | transferencias | G07 | G07-v1-008 | [ ] |
| beneficiary_not_allowed | transferencias | G07 | G07-v1-004 | [ ] |
| cancel_transfer | transferencias | G07 | G07-v1-002 | [ ] |
| declined_transfer | transferencias | G07 | G07-v1-003, G07-v1-005 | [ ] |
| failed_transfer | transferencias | G07 | G07-v1-003, G03-v1-006 | [ ] |
| receiving_money | transferencias | G07 | G07-v1-007 | [ ] |
| transfer_fee_charged | transferencias | G07 | G07-v1-006 | [ ] |
| transfer_into_account | transferencias | G07 | G07-v1-009, G13-v2-002 | [ ] |
| activate_my_card | obtencion_tarjeta | G08 | G08-v1-005 | [ ] |
| card_about_to_expire | obtencion_tarjeta | G08 | G08-v1-008 | [ ] |
| card_arrival | obtencion_tarjeta | G08 | G08-v1-003, G08-v1-004 | [ ] |
| card_delivery_estimate | obtencion_tarjeta | G08 | G08-v1-003 | [ ] |
| card_linking | obtencion_tarjeta | G08 | G08-v1-009 | [ ] |
| get_physical_card | obtencion_tarjeta | G08 | G08-v1-006 | [ ] |
| getting_spare_card | obtencion_tarjeta | G08 | G08-v1-007 | [ ] |
| order_physical_card | obtencion_tarjeta | G08 | G08-v1-002, G08-v1-003 | [ ] |
| visa_or_mastercard | obtencion_tarjeta | G08 | G08-v1-010 | [ ] |
| card_acceptance | problemas_uso_tarjeta | G09 | G09-v1-005 | [ ] |
| card_not_working | problemas_uso_tarjeta | G09 | G09-v1-002 | [ ] |
| change_pin | problemas_uso_tarjeta | G09 | G09-v1-007 | [ ] |
| contactless_not_working | problemas_uso_tarjeta | G09 | G09-v1-004 | [ ] |
| declined_card_payment | problemas_uso_tarjeta | G09 | G09-v1-003 | [ ] |
| pin_blocked | problemas_uso_tarjeta | G09 | G09-v1-006 | [ ] |
| card_payment_not_recognised | seguridad_fraude | G10 | G10-v2-005 | [ ] |
| cash_withdrawal_not_recognised | seguridad_fraude | G10 | G10-v2-006 | [ ] |
| compromised_card | seguridad_fraude | G10 | G10-v2-004, G10-v2-005 | [ ] |
| direct_debit_payment_not_recognised | seguridad_fraude | G10 | G10-v2-007 | [ ] |
| lost_or_stolen_card | seguridad_fraude | G10 | G10-v2-002 | [ ] |
| lost_or_stolen_phone | seguridad_fraude | G10 | G10-v2-003 | [ ] |
| Refund_not_showing_up | pagos_cargos | G11 | G11-v2-006 | [ ] |
| card_payment_fee_charged | pagos_cargos | G11 | G11-v2-007 | [ ] |
| extra_charge_on_statement | pagos_cargos | G11 | G11-v2-008 | [ ] |
| pending_card_payment | pagos_cargos | G11 | G11-v2-002 | [ ] |
| request_refund | pagos_cargos | G11 | G11-v2-005 | [ ] |
| reverted_card_payment? | pagos_cargos | G11 | G11-v2-003 | [ ] |
| transaction_charged_twice | pagos_cargos | G11 | G11-v2-004 | [ ] |
| apple_pay_or_google_pay | tarjetas_virtuales_pago_movil | G12 | G12-v2-006, G13-v2-004 | [ ] |
| disposable_card_limits | tarjetas_virtuales_pago_movil | G12 | G12-v2-004 | [ ] |
| get_disposable_virtual_card | tarjetas_virtuales_pago_movil | G12 | G12-v2-003 | [ ] |
| getting_virtual_card | tarjetas_virtuales_pago_movil | G12 | G12-v2-002 | [ ] |
| virtual_card_not_working | tarjetas_virtuales_pago_movil | G12 | G12-v2-005 | [ ] |
| automatic_top_up | recargas | G13 | G13-v2-011 | [ ] |
| balance_not_updated_after_cheque_or_cash_deposit | recargas | G13 | G13-v2-005 | [ ] |
| pending_top_up | recargas | G13 | G13-v2-008 | [ ] |
| supported_cards_and_currencies | recargas | G13 | G13-v2-003, G14-v2-002 | [ ] |
| top_up_by_bank_transfer_charge | recargas | G13 | G13-v2-006 | [ ] |
| top_up_by_card_charge | recargas | G13 | G13-v2-006 | [ ] |
| top_up_by_cash_or_cheque | recargas | G13 | G13-v2-002, G13-v2-005 | [ ] |
| top_up_failed | recargas | G13 | G13-v2-009 | [ ] |
| top_up_limits | recargas | G13 | G13-v2-007 | [ ] |
| top_up_reverted | recargas | G13 | G13-v2-010 | [ ] |
| topping_up_by_card | recargas | G13 | G13-v2-002, G13-v2-003 | [ ] |
| card_payment_wrong_exchange_rate | monedas_tipo_cambio | G14 | G14-v2-006, G14-v2-008 | [ ] |
| exchange_charge | monedas_tipo_cambio | G14 | G14-v2-005 | [ ] |
| exchange_rate | monedas_tipo_cambio | G14 | G14-v2-004, G14-v2-003 | [ ] |
| exchange_via_app | monedas_tipo_cambio | G14 | G14-v2-003 | [ ] |
| fiat_currency_support | monedas_tipo_cambio | G14 | G14-v2-002 | [ ] |
| wrong_exchange_rate_for_cash_withdrawal | monedas_tipo_cambio | G14 | G14-v2-007, G14-v2-008, G06-v2-005 | [ ] |
| age_limit | cuenta_identidad | G15 | G15-v2-002 | [ ] |
| country_support | cuenta_identidad | G15 | G15-v2-003, G15-v2-002 | [ ] |
| edit_personal_details | cuenta_identidad | G15 | G15-v2-008 | [ ] |
| passcode_forgotten | cuenta_identidad | G15 | G15-v2-009 | [ ] |
| terminate_account | cuenta_identidad | G15 | G15-v2-010 | [ ] |
| unable_to_verify_identity | cuenta_identidad | G15 | G15-v2-006 | [ ] |
| verify_my_identity | cuenta_identidad | G15 | G15-v2-004 | [ ] |
| verify_source_of_funds | cuenta_identidad | G15 | G15-v2-007 | [ ] |
| why_verify_identity | cuenta_identidad | G15 | G15-v2-005 | [ ] |

Fuera de alcance: `verify_top_up`: Código de verificación de la «tarjeta de recarga» del producto británico original: no tiene equivalente en FinAndes Demo y obligaría a hablar de códigos de verificación, que el asistente nunca pide (regla 7). Se trata como fuera de cobertura (G05-v2) y se deriva a un asesor.

Historial de ajustes del buscador: `artifacts/evaluation/retrieval_intents_v2/propuestas_guias.md` (propuestas y decisiones).
