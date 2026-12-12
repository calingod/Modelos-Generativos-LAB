# Casos de control · latencia_merged

- Adaptador: `artifacts/adapter/qwen15b_qlora_v3_borrador` · B (adaptador) · carga bf16 fusionado
- Buscador: modo multi, k=8, historial «seguimiento», anclas sí
- Checks OK 3/3 · gold mínimo recuperado 3/3 · con citas no recibidas 0 · sensibles repetidos (crudo) 0
- Latencia media 8.073 s (primer token 0.234 s, 70.333 tokens, 8.71 tok/s, prompt 1132.0 tokens)

| Caso | Historial | Recall gold | Gold mín. | Citas | No recibidas | Checks | s |
|---|---|---|---|---|---|---|---|
| CTRL-03-prestamo | no | 1.0 | True | G05-v2-003 | — | ✓ | 7.6959 |
| CTRL-05-apple-pay | no | 1.0 | True | G13-v2-004 G13-v2-002 | — | ✓ | 8.7562 |
| CTRL-07-cambio-de-tema | no | 1.0 | True | G14-v2-003 | — | ✓ | 7.7655 |

## Respuestas

**CTRL-03-prestamo** — Quiero pedir un préstamo personal.
- Recuperados: G15-v2-007 G08-v1-002 G08-v1-007 G13-v2-007 G04-v1-003 G13-v2-005 G04-v1-002 G05-v2-003
- Respuesta: Los préstamos personales están fuera de lo que puedo orientar, así que no voy a indicarle cómo pedirlo. Un asesor puede ayudarle en la Línea de Atención 24 horas o en el chat de la app [G05-v2-003].

**CTRL-05-apple-pay** — ¿Puedo recargar con Apple Pay?
- Recuperados: G13-v2-004 G12-v2-006 G13-v2-002 G12-v2-001 G11-v2-005 G13-v2-003 G11-v2-001 G13-v2-007
- Respuesta: No es posible recargar con Apple Pay; esa billetera solo sirve para pagar con la tarjeta de FinAndes Demo [G13-v2-004]. Si quiere recargar, use una transferencia, una tarjeta de débito de otra entidad o efectivo en una agencia [G13-v2-002].

**CTRL-07-cambio-de-tema** — Otra cosa, ¿cómo cambio dólares a soles en la app?
- Recuperados: G14-v2-003 G14-v2-005 G14-v2-001 G07-v1-007 G14-v2-002 G11-v2-007 G14-v2-004 G07-v1-009
- Respuesta: Puede cambiar dinero entre su cuenta en soles y su cuenta en dólares en la app, en Cuenta > Cambiar moneda; la app le muestra el tipo de cambio y el importe final antes de confirmar, y respetará esa cotización durante 2 minutos [G14-v2-003].
