---
document_id: G11
title: Pagos con tarjeta, cargos y reembolsos
entity: Fintech ficticia
topic: pagos_cargos
version: v3
source: guia_academica_ficticia
approved_on: 2026-12-12
reviewer: Jose Saldaña (R2) y Marlon Rivas (R1)
note: Guía redactada para el proyecto académico IntentAug (ISIA-119, UPAO). La entidad, canales, montos, comisiones y plazos son ficticios. v2 (28-11-2026): la sección del cargo de verificación se renombra como cargo extra pequeño en el estado de cuenta; v1 en data/archive/corpus/. v3 (2026-12-12): revisión de José y Marlon: cargo no reconocido como operación no reconocida (coherente con G10); v2 en data/archive/corpus/.
---

## Alcance
Esta guía aplica a pagos con tarjeta pendientes o revertidos, cobros duplicados, reembolsos de comercios, comisiones por pagos con tarjeta y cargos pequeños de verificación.

## Pago con tarjeta pendiente
Un pago con tarjeta figura como pendiente hasta que el comercio lo confirma, lo que suele tardar de 1 a 3 días hábiles. Mientras tanto el importe queda reservado. Si el comercio no lo confirma en 7 días hábiles, el importe se libera de forma automática.

## Pago revertido
Un pago revertido es una compra cuyo importe volvió a la cuenta porque el comercio la canceló, no la confirmó o la devolvió. Si el cliente aún quiere el producto, debe pagar de nuevo o consultar con el comercio.

## Cobro duplicado
Si una compra aparece dos veces, a veces uno de los movimientos es solo una reserva pendiente que se libera en hasta 7 días hábiles. Si ambos cargos quedan confirmados, el cliente registra un reclamo en Ayuda > Reclamos > Cargo con tarjeta, indicando la fecha, el comercio y el importe.

## Pedir un reembolso
Los reembolsos de compras los inicia el comercio, así que el cliente debe pedirlo primero al comercio. Si el comercio no responde o no entregó el producto, puede registrar un reclamo en Ayuda > Reclamos > Cargo con tarjeta. El asistente no puede cancelar pagos ni solicitar reembolsos.

## Reembolso que no aparece
Cuando el comercio procesa un reembolso, el importe puede tardar hasta 10 días hábiles en reflejarse en la cuenta. El cliente debe pedir al comercio la constancia del reembolso. Si pasado ese plazo no aparece, registra un reclamo con esa constancia en Ayuda > Reclamos > Cargo con tarjeta.

## Comisiones por pagos con tarjeta
Los pagos con tarjeta en soles o en dólares no tienen comisión de FinAndes Demo. Los pagos en otras monedas tienen una comisión de 2.5 % sobre el importe convertido. Algunos comercios cobran sus propios recargos, que no dependen de FinAndes Demo.

## Cargo extra pequeño en el estado de cuenta
Un cargo adicional o una tarifa adicional pequeña de S/ 1 o US$ 1 en el estado de cuenta suele ser un cargo temporal para verificar la tarjeta, que aparece al registrarla en un comercio en línea o en una billetera móvil. No es un cobro definitivo y se revierte en hasta 5 días hábiles. Si no se ha revertido después de ese plazo, el cliente puede reclamar en Ayuda > Reclamos > Cargo con tarjeta. Si es un cargo que no reconoce, lo trata como operación no reconocida: bloquea la tarjeta y reclama en Ayuda > Reclamos > Operación no reconocida.
