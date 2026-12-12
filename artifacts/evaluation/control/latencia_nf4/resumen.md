# Casos de control · latencia_nf4

- Adaptador: `artifacts/adapter/qwen15b_qlora_v3_borrador` · B (adaptador) · carga NF4 + LoRA
- Buscador: modo multi, k=8, historial «seguimiento», anclas sí
- Checks OK 3/3 · gold mínimo recuperado 3/3 · con citas no recibidas 0 · sensibles repetidos (crudo) 0
- Latencia media 22.772 s (primer token 0.472 s, 88.667 tokens, 3.89 tok/s, prompt 1132.0 tokens)

| Caso | Historial | Recall gold | Gold mín. | Citas | No recibidas | Checks | s |
|---|---|---|---|---|---|---|---|
| CTRL-03-prestamo | no | 1.0 | True | G05-v2-003 | — | ✓ | 17.9908 |
| CTRL-05-apple-pay | no | 1.0 | True | G13-v2-004 G13-v2-002 | — | ✓ | 24.9675 |
| CTRL-07-cambio-de-tema | no | 1.0 | True | G14-v2-003 G14-v2-002 G14-v2-005 | — | ✓ | 25.3563 |

## Respuestas

**CTRL-03-prestamo** — Quiero pedir un préstamo personal.
- Recuperados: G15-v2-007 G08-v1-002 G08-v1-007 G13-v2-007 G04-v1-003 G13-v2-005 G04-v1-002 G05-v2-003
- Respuesta: Los préstamos están fuera de las consultas que puedo orientar, así que no tengo guías disponibles sobre cómo solicitar uno. Para esa consulta, comuníquese con un asesor en la Línea de Atención 24 horas o en el chat de la app [G05-v2-003].

**CTRL-05-apple-pay** — ¿Puedo recargar con Apple Pay?
- Recuperados: G13-v2-004 G12-v2-006 G13-v2-002 G12-v2-001 G11-v2-005 G13-v2-003 G11-v2-001 G13-v2-007
- Respuesta: No: la cuenta no se puede recargar con Apple Pay, Google Pay ni desde un reloj inteligente; esas billeteras solo sirven para pagar con la tarjeta de FinAndes Demo [G13-v2-004]. Para recargar use una transferencia, una tarjeta de débito emitida en Perú o efectivo en una agencia [G13-v2-002].

**CTRL-07-cambio-de-tema** — Otra cosa, ¿cómo cambio dólares a soles en la app?
- Recuperados: G14-v2-003 G14-v2-005 G14-v2-001 G07-v1-007 G14-v2-002 G11-v2-007 G14-v2-004 G07-v1-009
- Respuesta: Puede cambiar dinero entre su cuenta en soles y su cuenta en dólares en la app, en Cuenta > Cambiar moneda; la app le muestra el tipo de cambio y el importe final antes de confirmar [G14-v2-003]. Las cuentas de FinAndes Demo están en soles y dólares [G14-v2-002], y el cambio no tiene comisión aparte [G14-v2-005].
