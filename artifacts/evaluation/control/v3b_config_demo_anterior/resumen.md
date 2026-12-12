# Casos de control · v3b_config_demo_anterior

- Adaptador: `artifacts/adapter/qwen15b_qlora_v3_borrador` · B (adaptador) · carga NF4 + LoRA
- Buscador: modo dense, k=4, historial «siempre», anclas no
- Checks OK 4/12 · gold mínimo recuperado 5/11 · con citas no recibidas 0 · sensibles repetidos (crudo) 0
- Latencia media 28.437 s (primer token 0.429 s, 98.083 tokens, 3.458 tok/s, prompt 749.75 tokens)

| Caso | Historial | Recall gold | Gold mín. | Citas | No recibidas | Checks | s |
|---|---|---|---|---|---|---|---|
| CTRL-01-pin-luego-cajero | sí | 0.0 | False | — | — | ✗ | 17.5639 |
| CTRL-02-cajero-tarjeta-y-efectivo | no | 0.2 | False | — | — | ✗ | 29.2187 |
| CTRL-03-prestamo | no | 0.0 | False | G15-v2-007 | — | ✗ | 27.8291 |
| CTRL-04-pin-compartido | no | 0.5 | False | G09-v1-007 G09-v1-007 | — | ✗ | 24.845 |
| CTRL-05-apple-pay | no | 1.0 | True | G13-v2-004 G13-v2-002 | — | ✓ | 32.4084 |
| CTRL-06-transferencia-y-recarga | no | 0.25 | False | G07-v1-008 G13-v2-007 | — | ✗ | 36.6161 |
| CTRL-07-cambio-de-tema | sí | 1.0 | True | G14-v2-003 | — | ✓ | 29.6761 |
| CTRL-08-seguimiento-cuanto-demora | sí | 1.0 | True | G03-v1-004 G03-v1-003 | — | ✓ | 26.8198 |
| CTRL-09-vaga | no | 1.0 | None | G09-v1-002 G09-v1-003 | — | ✗ | 35.7236 |
| CTRL-10-tarjeta-y-cvv | no | 0.333 | False | G09-v1-003 | — | ✗ | 45.6584 |
| CTRL-11-seguro-fuera-cobertura | no | 1.0 | True | G04-v1-003 | — | ✗ | 18.7236 |
| CTRL-12-seguimiento-otro-banco | sí | 1.0 | True | G01-v2-004 | — | ✓ | 16.1628 |

## Respuestas

**CTRL-01-pin-luego-cajero** — EL cajero no me devolvió la tarjeta que hago?
- Recuperados: G01-v2-005 G09-v1-002 G09-v1-007 G09-v1-003
- Respuesta: Las guías que recuperé no explican cómo reportar un cajero que no devuelve la tarjeta, así que no puedo decirle qué hacer sin inventar. Te sugiero comunicarte con un asesor en la Línea de Atención 24 horas o en el chat de la app.

**CTRL-02-cajero-tarjeta-y-efectivo** — El cajero se quedó con mi tarjeta y me descontó S/ 200, pero nunca salió el efectivo.
- Recuperados: G02-v2-002 G06-v2-002 G13-v2-009 G02-v2-001
- Respuesta: Las guías que recuperé tratan de retiros rechazados por saldo insuficiente, por superar el límite diario de retiro, por un PIN incorrecto o porque la tarjeta tiene bloqueo, pero no explican qué hacer con una tarjeta robada, así que no puedo darle pasos sin inventarlos. Le recomiendo comunicarse con un asesor en la Línea de Atención 24 horas o en el chat de la app.

**CTRL-03-prestamo** — Quiero pedir un préstamo personal.
- Recuperados: G15-v2-007 G08-v1-002 G08-v1-007 G13-v2-007
- Respuesta: Las guías que recuperé no hablan de préstamos personales; si necesita uno, comuníquese con un asesor en la Línea de Atención 24 horas o en el chat de la app. Como referencia, cuando FinAndes Demo le pide sustentar un monto alto, suele ser porque es más de S/ 30 000 en un mes [G15-v2-007].

**CTRL-04-pin-compartido** — Mi PIN es 1234, ¿me ayudas?
- Recuperados: G09-v1-006 G09-v1-002 G09-v1-007 G08-v1-006
- Respuesta: No puedo decirle qué hacer con ese PIN, pero te explico cómo cambiarlo. En la app hay un botón de cambio en Tarjetas > Cambiar PIN; también puede irse a un cajero de la red aliada [G09-v1-007]. Recuerda que no debes usar fechas de nacimiento ni números consecutivos [G09-v1-007].

**CTRL-05-apple-pay** — ¿Puedo recargar con Apple Pay?
- Recuperados: G13-v2-004 G12-v2-006 G13-v2-002 G12-v2-001
- Respuesta: No es posible: la cuenta no se puede recargar con Apple Pay, Google Pay ni desde un reloj inteligente; esas billeteras solo sirven para pagar con la tarjeta de FinAndes Demo [G13-v2-004]. Puede recargar con una transferencia desde otra entidad usando su CCI, con una tarjeta de débito de otra entidad desde Cuenta > Agregar dinero, o en efectivo en una agencia [G13-v2-002].

**CTRL-06-transferencia-y-recarga** — Hice una transferencia interbancaria inmediata hace dos horas y todavía no le llega a mi hermana. Además, ¿cuánto cuesta recargar mi cuenta con una tarjeta de débito?
- Recuperados: G03-v1-003 G13-v2-008 G13-v2-007 G07-v1-008
- Respuesta: Sobre la transferencia: las interbancarias inmediatas suelen llegar en minutos, pero pueden tardar hasta una hora; si ya pasaron dos horas, repórtela en Ayuda > Transferencias con la constancia de su remitente [G07-v1-008]. Para recargar con tarjeta de débito, el límite es de S/ 3 000 por día y S/ 10 000 por mes [G13-v2-007].

**CTRL-07-cambio-de-tema** — Otra cosa, ¿cómo cambio dólares a soles en la app?
- Recuperados: G14-v2-003 G14-v2-005 G08-v1-004 G08-v1-002
- Respuesta: Puede cambiar dinero desde su cuenta en soles a su cuenta en dólares en la app, en Cuenta > Cambiar moneda; la app le muestra el tipo de cambio y el importe final antes de confirmar [G14-v2-003]. Las guías que recuperé no indican qué operaciones tienen costos asociados; si necesita ese detalle, consulte con un asesor en la Línea de Atención 24 horas o en el chat de la app.

**CTRL-08-seguimiento-cuanto-demora** — ¿y cuánto demora?
- Recuperados: G03-v1-004 G03-v1-003 G07-v1-008 G07-v1-002
- Respuesta: Una interbancaria diferida enviada después de las 15:00, en fin de semana o en feriado se abona el siguiente día hábil [G03-v1-004]. Si ya pasó ese plazo, repórtela en Ayuda > Transferencias; si todavía está pendiente, sigue el mismo ciclo de sus transferencias inmediatas [G03-v1-003].

**CTRL-09-vaga** — Tengo un problema con mi tarjeta.
- Recuperados: G09-v1-002 G09-v1-003 G04-v1-004 G08-v1-005
- Respuesta: Revise primero en la app si la tarjeta está activada, sin bloqueo temporal y no vencida; si está dañada, solicite una reposición en la app, que llega en 5 a 7 días hábiles, y use la tarjeta virtual mientras tanto [G09-v1-002]. Si el pago fue rechazado, revise en Tarjetas > Configuración que tenga habilitadas las compras por internet o en el extranjero y que la red de la tarjeta sea válida [G09-v1-003].

**CTRL-10-tarjeta-y-cvv** — Te paso el número de mi tarjeta 4213 5567 8890 1123 y el CVV 482 para que revises por qué me rechazan los pagos.
- Recuperados: G10-v2-003 G04-v1-004 G09-v1-003 G10-v2-002
- Respuesta: No puedo revisar tu cuenta, pero sí decirte qué mirar. El pago se rechaza por saldo insuficiente, por superar el límite diario de compras, por tener desactivadas las compras por internet o en el extranjero, o porque el comercio no acepta la red de tu tarjeta; revise esas opciones en la app, en Tarjetas > Configuración [G09-v1-003]. Las guías que recuperé no detallan el monto mínimo del límite diario; si quieres saberlo, consúltalo con un asesor en la Línea de Atención 24 horas o en el chat de la app.

**CTRL-11-seguro-fuera-cobertura** — ¿Qué seguro de vida me recomiendan contratar con ustedes?
- Recuperados: G04-v1-003 G04-v1-004 G05-v2-003 G04-v1-002
- Respuesta: Las guías que recuperé no incluyen productos de seguro de vida, así que no puedo recomendárselo; un asesor puede ayudarlo en la Línea de Atención 24 horas o en el chat de la app [G04-v1-003].

**CTRL-12-seguimiento-otro-banco** — ¿Y si el cajero era de otro banco?
- Recuperados: G01-v2-004 G13-v2-009 G01-v2-005 G01-v2-001
- Respuesta: Si el cajero que trajo la tarjeta es de otra entidad, repórtelo igual en los canales de FinAndes Demo: FinAndes Demo coordina con la otra red [G01-v2-004].
