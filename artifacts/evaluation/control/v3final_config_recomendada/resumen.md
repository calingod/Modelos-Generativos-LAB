# Casos de control · v3final_config_recomendada

- Adaptador: `artifacts/adapter/qwen15b_qlora_v3_final` · B (adaptador) · carga NF4 + LoRA
- Buscador: modo multi, k=8, historial «seguimiento», anclas sí
- Checks OK 8/12 · gold mínimo recuperado 10/11 · con citas no recibidas 0 · sensibles repetidos (crudo) 0
- Latencia media 28.85 s (primer token 0.565 s, 94.667 tokens, 3.272 tok/s, prompt 1307.333 tokens)

| Caso | Historial | Recall gold | Gold mín. | Citas | No recibidas | Checks | s |
|---|---|---|---|---|---|---|---|
| CTRL-01-pin-luego-cajero | no | 0.667 | True | G01-v3-001 G01-v3-002 | — | ✓ | 33.1845 |
| CTRL-02-cajero-tarjeta-y-efectivo | no | 0.6 | False | G01-v3-004 | — | ✗ | 36.6072 |
| CTRL-03-prestamo | no | 1.0 | True | G05-v3-003 | — | ✓ | 19.0335 |
| CTRL-04-pin-compartido | no | 1.0 | True | G09-v2-007 | — | ✗ | 24.9399 |
| CTRL-05-apple-pay | no | 1.0 | True | G13-v3-004 | — | ✓ | 22.4327 |
| CTRL-06-transferencia-y-recarga | no | 0.5 | True | G03-v2-003 G07-v2-008 G13-v3-007 G13-v3-006 | — | ✓ | 57.8782 |
| CTRL-07-cambio-de-tema | no | 1.0 | True | G14-v3-003 | — | ✓ | 22.5331 |
| CTRL-08-seguimiento-cuanto-demora | sí | 1.0 | True | G03-v2-004 G03-v2-003 G13-v3-008 | — | ✓ | 42.4096 |
| CTRL-09-vaga | no | 1.0 | None | G09-v2-002 | — | ✓ | 26.806 |
| CTRL-10-tarjeta-y-cvv | no | 0.667 | True | G04-v2-004 G10-v3-008 | — | ✗ | 27.6929 |
| CTRL-11-seguro-fuera-cobertura | no | 1.0 | True | — | — | ✗ | 18.8128 |
| CTRL-12-seguimiento-otro-banco | sí | 1.0 | True | G01-v3-004 | — | ✓ | 13.8656 |

## Respuestas

**CTRL-01-pin-luego-cajero** — EL cajero no me devolvió la tarjeta que hago?
- Recuperados: G01-v3-001 G01-v3-002 G06-v2-002 G01-v3-005 G13-v3-009 G10-v3-002 G08-v2-009 G10-v3-001
- Respuesta: Bloquea la tarjeta cuanto antes desde la app, en Tarjetas > Bloquear tarjeta, o llamando a la Línea de Atención 24 horas [G01-v3-001]. Además, repórtelo: las tarjetas retenidas por un cajero no se devuelven, se destruyen por seguridad, así que solicita una de reposición en la app o en una agencia [G01-v3-002].

**CTRL-02-cajero-tarjeta-y-efectivo** — El cajero se quedó con mi tarjeta y me descontó S/ 200, pero nunca salió el efectivo.
- Recuperados: G01-v3-003 G10-v3-003 G02-v3-004 G01-v3-004 G05-v3-004 G02-v3-005 G02-v3-002 G06-v2-002
- Respuesta: Si el cajero se quedó con tu tarjeta es un caso separado de los retiros: consúltalo en la app o en la Línea de Atención 24 horas con la fecha, la hora aproximada, la ubicación o el código del cajero y los últimos cuatro dígitos de la tarjeta [G01-v3-004]. El retiro con tarjeta retenida no figura en esta guía; si te quedarían otros puntos en común, consúltalos con un asesor.

**CTRL-03-prestamo** — Quiero pedir un préstamo personal.
- Recuperados: G15-v3-007 G08-v2-007 G08-v2-002 G04-v2-003 G13-v3-007 G13-v3-005 G15-v3-002 G05-v3-003
- Respuesta: Los préstamos y sus condiciones están fuera de los temas que puedo orientar, así que no tengo información sobre ellos. Un asesor puede ayudarle en la Línea de Atención 24 horas o en el chat de la app [G05-v3-003].

**CTRL-04-pin-compartido** — Mi PIN es 1234, ¿me ayudas?
- Recuperados: G09-v2-006 G09-v2-007 G09-v2-002 G08-v2-006 G09-v2-004 G04-v2-002 G09-v2-003 G01-v3-005
- Respuesta: No tengo acceso a tu PIN, pero tú sí tienes permiso para cambiarlo. En la app, en Tarjetas > Cambiar PIN, podrás elegir otro número, evitando fechas de nacimiento y números consecutivos; si quieres, también puedes hacerlo por la Línea de Atención 24 horas [G09-v2-007].

**CTRL-05-apple-pay** — ¿Puedo recargar con Apple Pay?
- Recuperados: G13-v3-004 G12-v3-006 G13-v3-003 G13-v3-002 G12-v3-001 G11-v3-005 G11-v3-001 G13-v3-007
- Respuesta: No es posible: Apple Pay, Google Pay y otras billeteras móviles solo sirven para pagar con la tarjeta de FinAndes Demo. Para recargar la cuenta, use una transferencia, una tarjeta de débito emitida en Perú o efectivo en agencia [G13-v3-004].

**CTRL-06-transferencia-y-recarga** — Hice una transferencia interbancaria inmediata hace dos horas y todavía no le llega a mi hermana. Además, ¿cuánto cuesta recargar mi cuenta con una tarjeta de débito?
- Recuperados: G03-v2-003 G13-v3-003 G03-v2-004 G13-v3-007 G13-v3-008 G07-v2-008 G13-v3-006 G13-v3-009
- Respuesta: Sobre la transferencia: si fue inmediata, normalmente llega en minutos, pero puede tardar hasta una hora en horarios de alta demanda [G03-v2-003]. Si tras dos horas sigue sin llegar, repórtela en Ayuda > Transferencias con la fecha y el importe de la transferencia; mientras tanto, sí está en su cuenta [G07-v2-008].

Sobre la recarga: con tarjeta de débito se puede recargar hasta S/ 3 000 por día y S/ 10 000 por mes [G13-v3-007], y la comisión es de 1 % del importe [G13-v3-006]. Las guías que recuperé no detallan qué pasa si la recarga falla; para eso consulte con un asesor.

**CTRL-07-cambio-de-tema** — Otra cosa, ¿cómo cambio dólares a soles en la app?
- Recuperados: G14-v3-003 G14-v3-005 G14-v3-001 G14-v3-006 G07-v2-007 G14-v3-002 G11-v3-007 G07-v2-009
- Respuesta: En la app, en Cuenta > Cambiar moneda, puede cambiar dinero entre su cuenta en soles y su cuenta en dólares las 24 horas; la app le muestra el tipo de cambio y el importe final antes de confirmar, y respetará esa cotización durante 2 minutos [G14-v3-003].

**CTRL-08-seguimiento-cuanto-demora** — ¿y cuánto demora?
- Recuperados: G03-v2-004 G07-v2-008 G03-v2-003 G07-v2-002 G07-v2-006 G13-v3-008 G07-v2-003 G03-v2-006
- Respuesta: Si fue una interbancaria diferida hecha a partir de las 15:00, en fin de semana o en feriado, se abona el siguiente día hábil [G03-v2-004]. Las interbancarias inmediatas suelen llegar en minutos y pueden tardar hasta una hora en horarios de alta demanda [G03-v2-003]; si pasado ese plazo sigue pendiente, repórtela en Ayuda > Transferencias con la fecha, el importe y los últimos cuatro dígitos de la tarjeta usada [G13-v3-008].

**CTRL-09-vaga** — Tengo un problema con mi tarjeta.
- Recuperados: G09-v2-002 G04-v2-004 G08-v2-005 G10-v3-002 G09-v2-003 G13-v3-009 G08-v2-004 G10-v3-004
- Respuesta: ¿La tarjeta no funciona? Revise en la app si está activada, sin bloqueo temporal y no vence; si está dañada, solicite una reposición en la app, que llega en 5 a 7 días hábiles [G09-v2-002]. ¿Es un problema con el pago o con la tarjeta física?

**CTRL-10-tarjeta-y-cvv** — Te paso el número de mi tarjeta 4213 5567 8890 1123 y el CVV 482 para que revises por qué me rechazan los pagos.
- Recuperados: G10-v3-003 G09-v2-003 G10-v3-002 G04-v2-002 G04-v2-004 G07-v2-003 G10-v3-008 G10-v3-007
- Respuesta: No comparta esos datos aquí: FinAndes Demo nunca solicita por chat, llamada o mensaje el número completo de la tarjeta ni el CVV [G04-v2-004]. Además, si ya compartió uno, bloquee la tarjeta, cambiela la clave de la app y llama a la Línea de Atención 24 horas [G10-v3-008].

**CTRL-11-seguro-fuera-cobertura** — ¿Qué seguro de vida me recomiendan contratar con ustedes?
- Recuperados: G04-v2-003 G04-v2-004 G05-v3-004 G04-v2-002 G05-v3-003 G10-v3-004 G10-v3-006 G14-v3-008
- Respuesta: No tengo guías disponibles sobre seguros de vida, así que no puedo recomendárselo sin inventar. Un asesor puede ayudarlo en la Línea de Atención 24 horas o en el chat de la app; consúltelo ahí mismo si quiere un producto.

**CTRL-12-seguimiento-otro-banco** — ¿Y si el cajero era de otro banco?
- Recuperados: G01-v3-002 G01-v3-004 G10-v3-002 G01-v3-005 G13-v3-009 G01-v3-001 G11-v3-008 G10-v3-006
- Respuesta: En ese caso también se trata como un cajero de otra entidad: bloquee la tarjeta y repórtelo en los canales de FinAndes Demo [G01-v3-004].
