# Casos de control · v3final_latencia_merged

- Adaptador: `artifacts/adapter/qwen15b_qlora_v3_final` · B (adaptador) · carga bf16 fusionado
- Buscador: modo multi, k=8, historial «seguimiento», anclas sí
- Checks OK 3/3 · gold mínimo recuperado 3/3 · con citas no recibidas 0 · sensibles repetidos (crudo) 0
- Latencia media 10.076 s (primer token 0.255 s, 75.667 tokens, 7.52 tok/s, prompt 1265.333 tokens)

| Caso | Historial | Recall gold | Gold mín. | Citas | No recibidas | Checks | s |
|---|---|---|---|---|---|---|---|
| CTRL-03-prestamo | no | 1.0 | True | G05-v3-003 | — | ✓ | 7.8566 |
| CTRL-05-apple-pay | no | 1.0 | True | G13-v3-004 | — | ✓ | 11.2234 |
| CTRL-07-cambio-de-tema | no | 1.0 | True | G14-v3-003 G14-v3-003 | — | ✓ | 11.1494 |

## Respuestas

**CTRL-03-prestamo** — Quiero pedir un préstamo personal.
- Recuperados: G15-v3-007 G08-v2-007 G08-v2-002 G04-v2-003 G13-v3-007 G13-v3-005 G15-v3-002 G05-v3-003
- Respuesta: Los préstamos personales están fuera de lo que puedo orientar, así que no tengo información sobre ellos. Un asesor puede ayudarle en la Línea de Atención 24 horas o en el chat de la app [G05-v3-003].

**CTRL-05-apple-pay** — ¿Puedo recargar con Apple Pay?
- Recuperados: G13-v3-004 G12-v3-006 G13-v3-003 G13-v3-002 G12-v3-001 G11-v3-005 G11-v3-001 G13-v3-007
- Respuesta: No es posible: la cuenta no se puede recargar con Apple Pay, Google Pay ni desde un reloj inteligente. Esas billeteras solo sirven para pagar con la tarjeta de FinAndes Demo. Para recargar use una transferencia, una tarjeta de débito emitida en Perú o efectivo en agencia [G13-v3-004].

**CTRL-07-cambio-de-tema** — Otra cosa, ¿cómo cambio dólares a soles en la app?
- Recuperados: G14-v3-003 G14-v3-005 G14-v3-001 G14-v3-006 G07-v2-007 G14-v3-002 G11-v3-007 G07-v2-009
- Respuesta: En la app, en Cuenta > Cambiar moneda, puede cambiar dinero entre su cuenta en soles y su cuenta en dólares las 24 horas sin comisión aparte [G14-v3-003]. El tipo de cambio se muestra antes de confirmar, y respetará esa cotización durante 2 minutos [G14-v3-003].
