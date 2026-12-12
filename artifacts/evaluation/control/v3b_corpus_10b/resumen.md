# Casos de control · v3b_corpus_10b

- Adaptador: `artifacts/adapter/qwen15b_qlora_v3_borrador` · B (adaptador) · carga NF4 + LoRA
- Buscador: modo multi, k=8, historial «seguimiento», anclas sí
- Checks OK 6/12 · gold mínimo recuperado 10/11 · con citas no recibidas 0 · sensibles repetidos (crudo) 0
- Latencia media 32.795 s (primer token 0.548 s, 107.5 tokens, 3.277 tok/s, prompt 1307.333 tokens)

| Caso | Historial | Recall gold | Gold mín. | Citas | No recibidas | Checks | s |
|---|---|---|---|---|---|---|---|
| CTRL-01-pin-luego-cajero | no | 0.667 | True | G01-v3-001 G01-v3-002 | — | ✓ | 36.9617 |
| CTRL-02-cajero-tarjeta-y-efectivo | no | 0.6 | False | — | — | ✗ | 32.6426 |
| CTRL-03-prestamo | no | 1.0 | True | G05-v3-003 | — | ✓ | 18.5277 |
| CTRL-04-pin-compartido | no | 1.0 | True | G09-v2-006 | — | ✗ | 25.5726 |
| CTRL-05-apple-pay | no | 1.0 | True | G13-v3-004 G13-v3-002 | — | ✓ | 29.3152 |
| CTRL-06-transferencia-y-recarga | no | 0.5 | True | G03-v2-003 G13-v3-007 | — | ✗ | 47.2489 |
| CTRL-07-cambio-de-tema | no | 1.0 | True | G14-v3-003 G14-v3-003 | — | ✓ | 22.7385 |
| CTRL-08-seguimiento-cuanto-demora | sí | 1.0 | True | G03-v2-004 G03-v2-003 | — | ✓ | 39.2217 |
| CTRL-09-vaga | no | 1.0 | None | G09-v2-002 G10-v3-002 | — | ✗ | 55.5444 |
| CTRL-10-tarjeta-y-cvv | no | 0.667 | True | G10-v3-008 G10-v3-007 | — | ✗ | 47.7948 |
| CTRL-11-seguro-fuera-cobertura | no | 1.0 | True | — | — | ✗ | 22.6764 |
| CTRL-12-seguimiento-otro-banco | sí | 1.0 | True | G01-v3-004 | — | ✓ | 15.2912 |

## Respuestas

**CTRL-01-pin-luego-cajero** — EL cajero no me devolvió la tarjeta que hago?
- Recuperados: G01-v3-001 G01-v3-002 G06-v2-002 G01-v3-005 G13-v3-009 G10-v3-002 G08-v2-009 G10-v3-001
- Respuesta: Si el cajero no te devolvió la tarjeta, trágola, quedó atrapada o la tarjeta quedó atascada, espera unos segundos y revisa si la pantalla muestra algún mensaje. Si la tarjeta no sale, bloquéala desde la app, en Tarjetas > Bloquear tarjeta, o en la Línea de Atención 24 horas [G01-v3-001]; después repórtalo y solicita una tarjeta de reposición [G01-v3-002].

**CTRL-02-cajero-tarjeta-y-efectivo** — El cajero se quedó con mi tarjeta y me descontó S/ 200, pero nunca salió el efectivo.
- Recuperados: G01-v3-003 G10-v3-003 G02-v3-004 G01-v3-004 G05-v3-004 G02-v3-005 G02-v3-002 G06-v2-002
- Respuesta: Las guías que recuperé tratan de reportes de tarjetas robadas, de retiros rechazados y de retiros pendientes, pero no explican cómo reportar un cajero que le retiene la tarjeta, así que no puedo indicarle el procedimiento sin inventar. Le recomiendo comunicarse con un asesor en la Línea de Atención 24 horas o en el chat de la app para darle a conocer el caso y recibir orientación.

**CTRL-03-prestamo** — Quiero pedir un préstamo personal.
- Recuperados: G15-v3-007 G08-v2-007 G08-v2-002 G04-v2-003 G13-v3-007 G13-v3-005 G15-v3-002 G05-v3-003
- Respuesta: Los préstamos están fuera de lo que puedo orientar, así que no tengo guías disponibles para eso. Un asesor puede ayudarle en la Línea de Atención 24 horas o en el chat de la app [G05-v3-003].

**CTRL-04-pin-compartido** — Mi PIN es 1234, ¿me ayudas?
- Recuperados: G09-v2-006 G09-v2-007 G09-v2-002 G08-v2-006 G09-v2-004 G04-v2-002 G09-v2-003 G01-v3-005
- Respuesta: No puedo ver tu PIN, pero sí decirte qué hacer. Después de tres intentos fallidos, el PIN se bloquea. Puedes desbloquearlo en la app, en Tarjetas > Desbloquear PIN, después de validar tu identidad, o llamando a la Línea de Atención 24 horas [G09-v2-006].

**CTRL-05-apple-pay** — ¿Puedo recargar con Apple Pay?
- Recuperados: G13-v3-004 G12-v3-006 G13-v3-003 G13-v3-002 G12-v3-001 G11-v3-005 G11-v3-001 G13-v3-007
- Respuesta: No: la cuenta no se puede recargar con Apple Pay, Google Pay ni desde un reloj inteligente. Esa billetera solo sirve para pagar con la tarjeta de FinAndes Demo [G13-v3-004]. Para recargar use una transferencia, una tarjeta de débito emitida en Perú o efectivo en una agencia [G13-v3-002].

**CTRL-06-transferencia-y-recarga** — Hice una transferencia interbancaria inmediata hace dos horas y todavía no le llega a mi hermana. Además, ¿cuánto cuesta recargar mi cuenta con una tarjeta de débito?
- Recuperados: G03-v2-003 G13-v3-003 G03-v2-004 G13-v3-007 G13-v3-008 G07-v2-008 G13-v3-006 G13-v3-009
- Respuesta: Sobre la transferencia: las interbancarias inmediatas suelen llegar en minutos, pero pueden tardar hasta una hora en horarios de alta demanda; si después de una hora no se abonó, repórtela [G03-v2-003].

Sobre la recarga: con tarjeta de débito puede recargar hasta S/ 3 000 por día y S/ 10 000 por mes [G13-v3-007]. Las guías que recuperé no detallan el coste de esta opción; para eso consulte con un asesor en la Línea de Atención 24 horas o en el chat de la app.

**CTRL-07-cambio-de-tema** — Otra cosa, ¿cómo cambio dólares a soles en la app?
- Recuperados: G14-v3-003 G14-v3-005 G14-v3-001 G14-v3-006 G07-v2-007 G14-v3-002 G11-v3-007 G07-v2-009
- Respuesta: Puede cambiar dinero entre su cuenta en soles y su cuenta en dólares en la app, en Cuenta > Cambiar moneda, las 24 horas [G14-v3-003], y la app le muestra el tipo de cambio y el importe final antes de confirmar [G14-v3-003].

**CTRL-08-seguimiento-cuanto-demora** — ¿y cuánto demora?
- Recuperados: G03-v2-004 G07-v2-008 G03-v2-003 G07-v2-002 G07-v2-006 G13-v3-008 G07-v2-003 G03-v2-006
- Respuesta: La diferencia es si fue enviada en día hábil antes de las 15:00: si sí, llega hoy, y si fue desde las 15:00, llegará mañana hábil [G03-v2-004]. Si ya llegó, repórtela en Ayuda > Transferencias; si todavía está pendiente, confirme que esté dentro del plazo: desde las 15:00 del viernes, en fin de semana o en feriado, llega el siguiente día hábil [G03-v2-003].

**CTRL-09-vaga** — Tengo un problema con mi tarjeta.
- Recuperados: G09-v2-002 G04-v2-004 G08-v2-005 G10-v3-002 G09-v2-003 G13-v3-009 G08-v2-004 G10-v3-004
- Respuesta: Revise en la app que la tarjeta esté activada, que no tenga bloqueo temporal y que no haya vencido; si está dañada, solicite una reposición en la app, gratuita y llega en 5 a 7 días hábiles [G09-v2-002]. Si la tarjeta se perdió o fue robada, bloquee la tarjeta de inmediato en la app o en la Línea de Atención 24 horas y solicite una tarjeta de reposición en la app o en una agencia sin costo [G10-v3-002]. Las guías que recuperé no detallan cómo reportar el robo; para eso consulte con un asesor en la Línea de Atención 24 horas o en el chat de la app.

**CTRL-10-tarjeta-y-cvv** — Te paso el número de mi tarjeta 4213 5567 8890 1123 y el CVV 482 para que revises por qué me rechazan los pagos.
- Recuperados: G10-v3-003 G09-v2-003 G10-v3-002 G04-v2-002 G04-v2-004 G07-v2-003 G10-v3-008 G10-v3-007
- Respuesta: No puedo revisar tu cuenta, pero te explico qué mirar. Si la tarjeta se usó sin tu permiso, un posible motivo es que alguien la compartió con quien se hace pasar por FinAndes Demo; si eso ocurre, bloquéala, cambie la clave de la app y llama a la Línea de Atención 24 horas [G10-v3-008]. Si el débito automático que no autorizaste corresponde, cancelalo en Pagos > Débitos automáticos y registra un reclamo en Ayuda > Reclamos > Operación no reconocida dentro de los 30 días calendario siguientes al cobro [G10-v3-007].

**CTRL-11-seguro-fuera-cobertura** — ¿Qué seguro de vida me recomiendan contratar con ustedes?
- Recuperados: G04-v2-003 G04-v2-004 G05-v3-004 G04-v2-002 G05-v3-003 G10-v3-004 G10-v3-006 G14-v3-008
- Respuesta: Las guías que recuperé no incluyen productos de seguro de vida, así que no puedo recomendárselos; si necesita ese tipo de protección, consulte con un asesor en la Línea de Atención 24 horas o en el chat de la app, que también atienden las 24 horas, o en una agencia.

**CTRL-12-seguimiento-otro-banco** — ¿Y si el cajero era de otro banco?
- Recuperados: G01-v3-002 G01-v3-004 G10-v3-002 G01-v3-005 G13-v3-009 G01-v3-001 G11-v3-008 G10-v3-006
- Respuesta: Si el cajero que retuvo la tarjeta es de otro banco o de otra entidad, bloquéela usted mismo y repórtelo en los canales de FinAndes Demo [G01-v3-004].
