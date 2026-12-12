---
document_id: G14
title: Monedas y tipo de cambio (tasa de cambio)
entity: Fintech ficticia
topic: monedas_tipo_cambio
version: v3
source: guia_academica_ficticia
approved_on: 2026-12-12
reviewer: Jose Saldaña (R2) y Marlon Rivas (R1)
note: Guía redactada para el proyecto académico IntentAug (ISIA-119, UPAO). La entidad, canales, comisiones y plazos son ficticios. v2 (28-11-2026): usa también «tasa de cambio» y separa pagos con tarjeta y retiros en cajeros del extranjero; v1 en data/archive/corpus/. v3 (2026-12-12): revisión de José y Marlon: comisión de 2.5 % y tarifa de S/ 15 explícitas; v2 en data/archive/corpus/.
---

## Alcance
Esta guía aplica a las monedas disponibles en FinAndes Demo, al cambio entre soles y dólares en la app, al tipo de cambio o tasa de cambio y su costo, y a la conversión de pagos y retiros en otras monedas.

## Monedas disponibles
Las cuentas de FinAndes Demo están en soles y en dólares. No se pueden mantener saldos en otras monedas. Las compras y los retiros en otras monedas se convierten de forma automática a la moneda de la cuenta.

## Cambiar soles y dólares en la app
El cliente puede cambiar dinero entre su cuenta en soles y su cuenta en dólares en la app, en Cuenta > Cambiar moneda, las 24 horas. La app muestra el tipo de cambio y el importe final antes de confirmar, y respeta esa cotización durante 2 minutos.

## Tipo de cambio o tasa de cambio
El tipo de cambio, también llamado tasa de cambio, de compra y de venta de dólares se publica en la app, en Cuenta > Tipo de cambio, y se actualiza durante el día. El asistente no conoce la cotización del momento.

## Costo del cambio de moneda
El cambio entre soles y dólares en la app no tiene una comisión aparte: el costo ya está incluido en el tipo de cambio que se muestra antes de confirmar.

## Pagos con tarjeta en otras monedas: tasa de cambio
Los pagos con tarjeta en otras monedas se convierten con la tasa de cambio de la red internacional del día en que la red procesa la operación, que puede ser posterior al día de la compra. Por eso el importe final puede diferir del que se vio al pagar. Los pagos en monedas distintas de soles y dólares tienen además una comisión de 2.5 % sobre el importe convertido; los pagos en soles o dólares no tienen comisión de FinAndes Demo.

## Retiros en cajeros del extranjero: tasa de cambio
Los retiros de efectivo en un cajero automático del extranjero se convierten con la tasa de cambio de la red internacional del día en que la red procesa el retiro, que puede diferir de la que mostró el cajero. A esa conversión se suma la tarifa de S/ 15 por retiro en el extranjero y el cargo propio del cajero, si lo hay.

## Reclamar el tipo de cambio aplicado
Si el cliente cree que el tipo de cambio o la tasa de cambio aplicada a un pago o a un retiro en cajero no corresponde, registra un reclamo en Ayuda > Reclamos > Cargo con tarjeta, con la fecha, el comercio o cajero y el importe. FinAndes Demo responde en un plazo de hasta 15 días hábiles.
