# Revisión de guías — Marlon (R1)

## G01 (v2) — G01_tarjeta_retenida_v2.md

- [x] Metadatos, título y orden de secciones revisados: sin observaciones.

- **G01-v2-001** · Qué hacer si el cajero se tragó la tarjeta — **Con observación**
  Intención: card_swallowed
  Problema 1: la sección solo explica el bloqueo. Si el buscador recupera únicamente este fragmento (como pasó en la demo), el modelo no sabe que después hay que reportar y pedir reposición. Tampoco menciona esperar unos segundos ni revisar el mensaje del cajero.
  Problema 2: el caso de control CTRL-01 («EL cajero no me devolvió la tarjeta») no recupera esta sección porque no usa la expresión «no devolvió». (No se agregan esas palabras a G06-v2-002 para no aumentar la confusión entre G06 y G01.)
  Propuesta: "Si el cajero automático no devolvió la tarjeta, se la tragó, se quedó con ella o la tarjeta quedó atascada, espere unos segundos y revise si la pantalla muestra algún mensaje. Si la tarjeta no sale, lo primero es bloquearla desde la app FinAndes Demo, en Tarjetas > Bloquear tarjeta, o llamando a la Línea de Atención 24 horas. Después, reporte la retención y solicite una tarjeta de reposición. El asistente virtual no puede bloquear tarjetas; solo indica cómo hacerlo."
  Referencia de buenas prácticas (no copiar texto): https://www.viabcp.com/blog-bcp/cajero-trago-tarjeta-que-hacer

- **G01-v2-002** · ¿Se puede recuperar la tarjeta que se quedó en el cajero? — **Con observación**
  Intención: card_swallowed
  Problema 1: el plazo de 5 a 7 días hábiles no indica desde cuándo se cuenta, ni si la reposición tiene costo.
  Problema 2: dice «aunque el cajero sea de FinAndes Demo», pero FinAndes Demo no tiene cajeros propios (G06 y G09 hablan solo de la red aliada). Decisión D10.
  Propuesta: cambiar «aunque el cajero sea de FinAndes Demo» por «aunque el cajero sea de la red aliada de FinAndes Demo», y reemplazar la última oración por "La tarjeta nueva no tiene costo y se entrega en un plazo de 5 a 7 días hábiles contados desde la solicitud de reposición."

- **G01-v2-003** · Cómo reportar la tarjeta retenida en el cajero — **Con observación**
  Intención: card_swallowed
  Problema: dice «si el cajero pertenece a FinAndes Demo o a otra red», pero FinAndes Demo no tiene cajeros propios (decisión D10).
  Propuesta: cambiar por «si el cajero es de la red aliada de FinAndes Demo o de otra red».
  Sugerencia opcional: añadir al final "Después del reporte, revise sus movimientos en la app por si aparece alguna operación que no reconoce."  


- **G01-v2-004** · Cajero de otro banco que se quedó con la tarjeta — **Con observación**
  Intención: card_swallowed
  Problema: la redacción se entiende, pero solo menciona el reporte y no recuerda que la
  tarjeta igual debe bloquearse.
  Propuesta: "Si el cajero que retuvo la tarjeta es de otro banco, el cliente igual la
  bloquea y la reporta en los canales de FinAndes Demo (app o Línea de Atención 24 horas).
  No necesita acudir al otro banco: FinAndes Demo coordina con esa red."

- **G01-v2-005** · Personas que ofrecen ayuda junto al cajero — **Aprobado**
  Sin observaciones.

## G02 (v2) — G02_retiro_sin_efectivo_v2.md

- [x] Metadatos, título y orden de secciones revisados: sin observaciones.

- **G02-v2-001** · Retiro de efectivo que aparece como pendiente — **Con observación**
  Intención: pending_cash_withdrawal
  Problema 1: el plazo de 48 horas no indica desde cuándo se cuenta (coincide con la observación de José).
  Problema 2: no indica qué hacer si el cajero entregó una cantidad menor a la pedida.
  Propuesta: "Un retiro en cajero puede aparecer en la app como pendiente o retenido. Si el cliente recibió el efectivo, es normal: el movimiento se confirma en un plazo de hasta 48 horas desde el retiro y no se cobra dos veces. Si el cajero no entregó el dinero, el importe retenido se revierte de forma automática en hasta 48 horas desde el intento de retiro; si después de ese plazo sigue descontado, el cliente debe registrar un reclamo.
  Si el cajero entregó una cantidad menor a la pedida, el cliente registra el reclamo sin esperar las 48 horas."
  Decisión del equipo: D1 y D2 (ver «Decisiones nuevas que salen de este borrador»).

- **G02-v2-002** · El cajero no dio el dinero o dio menos: datos para el reclamo — **Aprobado con sugerencia opcional**
  Intención: wrong_amount_of_cash_received
  Sugerencia: reemplazar «Si el cajero emitió una constancia, el cliente debe conservarla.» por "Si el cajero emitió una constancia, consérvela: es la principal evidencia del reclamo; si no la emitió, el reclamo se registra igual con los datos indicados. FinAndes Demo verifica lo informado con el cuadre del cajero y los registros de la operación; el cliente no necesita presentar otra prueba."
  Referencia (no copiar texto): https://larepublica.pe/economia/2024/12/22/el-cajero-te-dio-menos-dinero-de-la-cantidad-solicitada-o-te-entrego-billetes-falsos-esto-debes-hacer-atmp-1696332 


- **G02-v2-003** · Dónde reclamar un retiro no entregado o incompleto — **Con observación**
  Intenciones: pending_cash_withdrawal, wrong_amount_of_cash_received
  Problema: no dice dónde encontrar el número de la Línea de Atención. Si además el cajero retuvo la tarjeta, el cliente no tiene el reverso de la tarjeta para verlo.
  Propuesta: reemplazar "o llamando a la Línea de Atención 24 horas" por "o llamando a la Línea de Atención 24 horas, cuyo número figura en la app y en el reverso de la tarjeta".
  No se propone un número exacto: es una fintech ficticia y un número inventado podría coincidir con uno real.

- **G02-v2-004** · Plazo de respuesta del reclamo por retiro — **Aprobado**
  Sin observaciones.

- **G02-v2-005** · Lo que el asistente no puede hacer con un reclamo de retiro — **Aprobado**
  Sin observaciones.


## G03 (v1) — G03_transferencia_pendiente.md

- [x] Metadatos, título y orden de secciones revisados: sin observaciones.

- **G03-v1-001** · Alcance — **Aprobado**

- **G03-v1-002** · Transferencias entre cuentas FinAndes Demo — **Aprobado**

- **G03-v1-003** · Transferencias interbancarias inmediatas — **Con observación**
  Intenciones: pending_transfer, transfer_not_received_by_recipient, transfer_timing
  Problema: dice que pueden tardar hasta una hora, pero no qué hacer si pasa ese plazo
  (G03-v1-002 sí lo indica para las transferencias internas).
  Propuesta: añadir al final "Si después de una hora no se abonó, el cliente debe reportarla."
  Nota: no se agrega la comisión (S/ 3.50); ya está en G07-v1-006 y mezclar temas confunde al buscador.

- **G03-v1-004** · Transferencias interbancarias diferidas — **Con observación**
  Intenciones: pending_transfer, transfer_not_received_by_recipient, transfer_timing
  Problema: no indica cuándo se abonan las diferidas hechas antes de las 15:00 ni qué pasa a las 15:00 en punto (coincide con la observación de José).
  Propuesta: "Las transferencias interbancarias diferidas se procesan por ciclos. Las realizadas en día hábil antes de las 15:00 horas se abonan el mismo día; las realizadas a partir de las 15:00 horas, en fin de semana o en feriado se abonan el siguiente día hábil."
  Decisión del equipo: D3 (ver «Decisiones nuevas que salen de este borrador»).
  Referencia (no copiar texto): https://www.viabcp.com/blog-bcp/errores-transferencias-bancarias-que-hacer

- **G03-v1-005** · Datos para el reporte — **Aprobado**

- **G03-v1-006** · Transferencias rechazadas — **Con observación**
  Intención: failed_transfer
  Problema: el plazo de 2 días hábiles no indica desde cuándo se cuenta.
  Propuesta: "...el importe se devuelve a la cuenta de origen en un plazo de hasta 2 días hábiles contados desde que la transferencia figura como rechazada en la app."

- **G03-v1-007** · Canal de reporte — **Con observación**
  Intenciones: pending_transfer, transfer_not_received_by_recipient
  Problema: no dice dónde encontrar el número de la Línea de Atención.
  Propuesta: "...o en la Línea de Atención 24 horas, cuyo número figura en la app y en el reverso de la tarjeta."

## G04 (v1) — G04_canales_y_seguridad.md

- [x] Metadatos, título y orden de secciones revisados: sin observaciones.

- **G04-v1-001** · Canales oficiales — **Con observación**
  Problema: no incluye el chat de la app, aunque G04-v1-003, G05 y G08 lo usan como canal.
  Propuesta: "Los canales oficiales de FinAndes Demo son la app FinAndes Demo y su chat, la
  Línea de Atención 24 horas, cuyo número figura en la app y en el reverso de la tarjeta, y
  las agencias."

- **G04-v1-002** · Datos que nunca se solicitan — **Con observación**
  Problema: no indica qué hacer si alguien pide esos datos ni si el cliente ya los compartió (caso real de la demo: "Mi PIN es 1234").
  Propuesta: añadir al final "Si alguien los pide en nombre de FinAndes Demo, el cliente no debe entregarlos. Si ya compartió alguno, debe bloquear la tarjeta, cambiar su clave de la app y llamar a la Línea de Atención 24 horas." (Alineado con G10-v2-008.)

- **G04-v1-003** · Atención humana — **Con observación**
  Problema: no menciona la atención presencial en agencias, aunque G01, G10, G13 y G15
  envían al cliente a una agencia para trámites concretos. Ninguna guía indica el horario de atención.
  Propuesta: "El cliente puede pedir hablar con un asesor en la Línea de Atención 24 horas o en el chat de la app, que también atiende las 24 horas, o acudir a una agencia de lunes a viernes de 9:00 a 18:00 y los sábados de 9:00 a 13:00. Las gestiones que requieren autenticación se completan en esos canales."
  Decisión del equipo: D5 (ver «Decisiones nuevas que salen de este borrador»).
  
- **G04-v1-004** · Sospecha de fraude — **Aprobado**
  Sin observaciones (coherente con G10).

## G05 (v2) — G05_alcance_asistente_v2.md

- [x] Metadatos, título y orden de secciones revisados: sin observaciones.

- **G05-v2-001** · Capacidades del asistente — **Aprobado**
- **G05-v2-002** · Temas cubiertos — **Aprobado**
  Coincide con las 10 familias de las guías.

- **G05-v2-003** · Temas fuera de cobertura — **Con observación**
  Problema 1: no dice dónde encontrar el número de la Línea de Atención.
  Problema 2: solapamiento con G13 (cheques) y G07 (transferencias con el extranjero): esas guías sí responden que FinAndes Demo no ofrece esos servicios, mientras G05 indica derivar.
  Problema 3: en Perú «recarga» también se entiende como recarga de saldo de celular (decisión D11).
  Propuesta: añadir «recargas de saldo de celular» a la lista de temas fuera de cobertura y reemplazar la última oración por "En esos casos el asistente lo indica y ofrece contacto con un asesor por la Línea de Atención 24 horas, cuyo número figura en la app y en el reverso de la tarjeta, o por el chat de la app. Para cheques y transferencias con el extranjero, el asistente puede informar que FinAndes Demo no ofrece esos servicios, según las guías de recargas y de transferencias, pero no orienta sobre cómo realizarlos en otras entidades."

- **G05-v2-004** · Evidencia insuficiente — **Con observación**
  Problema: no distingue entre evidencia parcial y ausencia total de evidencia, y no nombra los canales del asesor. Puede leerse como "si falta algo, derivar todo", que es la derivación excesiva observada en el v3 borrador.
  Propuesta: "Si las guías disponibles responden solo una parte de la consulta, el asistente responde primero esa parte y luego indica qué no puede confirmar. Si no permiten responder con seguridad, explica la limitación, no inventa plazos ni condiciones y ofrece contacto con un asesor por la Línea de Atención 24 horas o el chat de la app."

## G06 (v2) — G06_cajeros_efectivo_v2.md

- [x] Metadatos, título y orden de secciones revisados.

- **G06-v2-001** · Qué cajeros aceptan la tarjeta — **Aprobado**
  (La red internacional no se nombra: ver G08-v1-010.)

- **G06-v2-002** · Retiro rechazado en el cajero — **Aprobado**
  Nota: es la sección que el buscador confunde con G01. No se le agregan palabras de tarjeta retenida; la corrección va en G01-v2-001.

- **G06-v2-003** · Límite diario de retiro — **Aprobado**

- **G06-v2-004** · Tarifas por retirar efectivo en Perú — **Aprobado**

- **G06-v2-005** · Tarifas en el extranjero — **Aprobado**

## G07 (v1) — G07_transferencias_operaciones.md

- [x] Metadatos, título y orden de secciones revisados.

- **G07-v1-001** · Alcance — **Aprobado**

- **G07-v1-002** · Cancelar una transferencia — **Aprobado con sugerencia opcional**
  Texto: «Si ya se procesó, el cliente debe pedir la devolución al destinatario.»
  Sugerencia: añadir «FinAndes Demo no puede revertirla sin el consentimiento del destinatario.»

- **G07-v1-003** · Transferencia que no se pudo enviar — **Con observación**
  Texto: «aplica el plazo de devolución de la guía de transferencia pendiente». Remite a otra guía sin dar el dato. 
  Propuesta: «…el importe vuelve a la cuenta de origen en hasta 2 días hábiles contados desde que la transferencia figura como rechazada en la app.» (Mismo plazo y punto de inicio que la propuesta para G03-v1-006.)

- **G07-v1-004** · Destinatario no permitido — **Aprobado**

- **G07-v1-005** · Límites de transferencia — **Aprobado**

- **G07-v1-006** · Comisiones por transferencia — **Aprobado**

- **G07-v1-007** · Recibir dinero — **Aprobado**

- **G07-v1-008** · Dinero recibido que no aparece — **Con observación**
  Texto: «las diferidas enviadas después de las 15:00, en fin de semana o en feriado se abonan el siguiente día hábil». Repite la regla de G03-v1-004: si se corrige G03 (diferidas antes de las 15:00), esta sección debe decir lo mismo. Propuesta: «…las diferidas enviadas en día hábil antes de las 15:00 se abonan el mismo día, y las enviadas a partir de las 15:00, en fin de semana o en feriado, el siguiente día hábil.»

- **G07-v1-009** · Pasar dinero a la cuenta — **Aprobado**

## G08 (v1) — G08_obtencion_tarjeta.md

- [x] Metadatos, título y orden de secciones revisados.

- **G08-v1-001** · Alcance — **Aprobado**

- **G08-v1-002** · Solicitar la tarjeta física — **Con observación**
  Texto: «La primera tarjeta física no tiene costo». La palabra «primera» da a entender que las
  siguientes tarjetas físicas sí se cobran, pero la renovación (G08-v1-008), el reenvío cuando no
  llega (G08-v1-004) y la reposición (decisión de abajo) son sin costo. Solo la tarjeta adicional
  cuesta (G08-v1-007).
  Propuesta: reemplazar la última oración por «La tarjeta física no tiene costo; solo las tarjetas
  adicionales tienen un costo, indicado en la sección de tarjeta adicional.»

- **G08-v1-003** a **G08-v1-006** — **Aprobado**
  (003: «5 a 7 días hábiles desde la solicitud», coherente con la propuesta para G01-v2-002.)

- **G08-v1-007** · Tarjeta adicional — **Con observación**
  Texto: «familiares mayores de 18 años». G15-v2-002 dice «ser mayor de 18 años». Ninguna aclara si alguien de exactamente 18 años califica. Propuesta: usar en ambas «de 18 años o más».

- **G08-v1-008** · Tarjeta por vencer — **Aprobado**

- **G08-v1-009** · Volver a usar una tarjeta encontrada — **Aprobado**

- **G08-v1-010** · Red de la tarjeta — **Con observación**
  Texto: «pertenece a una red internacional de pagos, que figura en el anverso». Ninguna guía usa las
  palabras «Visa» ni «Mastercard», y por eso el buscador tuvo recall de sección 0,00 en la intención
  visa_or_mastercard. Propuesta: «La tarjeta de FinAndes Demo pertenece a una red internacional de
  pagos, Visa o Mastercard, que figura en el anverso de la tarjeta y en la app, en Tarjetas >
  Detalle. El cliente no puede elegir la red al solicitar la tarjeta.» (Decisión: nombrar las marcas
  como medio de pago, igual que se aceptó con Apple Pay y Google Pay.)

**Hueco entre guías (decisión, opción A):** ninguna guía dice si la tarjeta de **reposición** tiene
costo (G01-v2-002, G09-v1-002 y G10-v2-002 la mencionan; solo G08-v1-004 dice «sin costo» cuando el
envío no llegó). Propuesta: añadir «La reposición no tiene costo.» en G01-v2-002, G09-v1-002 y
G10-v2-002, y ajustar G08-v1-002 como se indica arriba, para que todas las guías digan lo mismo:
la tarjeta física, su renovación y su reposición son sin costo; solo la adicional cuesta S/ 15.

## G09 (v1) — G09_uso_tarjeta.md

- [x] Metadatos, título y orden de secciones revisados.

- **G09-v1-001** · Alcance — **Aprobado**

- **G09-v1-002** · Tarjeta que no funciona — **Aprobado**

- **G09-v1-003** · Pago con tarjeta rechazado — **Con observación**
  Texto: «por superar el límite diario de compras». Ninguna guía dice cuál es ese límite (sí existen los de retiro, transferencia, recarga y tarjeta de un solo uso). Propuesta (decisión): añadir «El límite diario de compras es de S/ 5 000 y se puede consultar y reducir en Tarjetas > Límites.»

- **G09-v1-004** · Pagos sin contacto — **Aprobado**

- **G09-v1-005** · Dónde se acepta la tarjeta — **Aprobado** (red sin nombre: ver G08-v1-010)

- **G09-v1-006** · PIN bloqueado — **Aprobado**

- **G09-v1-007** · Cambiar el PIN — **Aprobado**
  Nota: menciona solo la red aliada, coherente con la decisión D10 (FinAndes Demo no tiene cajeros propios). La corrección va en G01-v2-002 y G01-v2-003.

## G10 (v2) — G10_seguridad_fraude_v2.md

- [x] Metadatos, título y orden de secciones revisados.

- **G10-v2-001** a **G10-v2-005** — **Aprobado**
  (002 y 004 coherentes con G01 y G08; 005: 30 días calendario para reclamar y 15 días hábiles de
  respuesta, coherente con G02 y G14.)

- **G10-v2-006** · Retiro de efectivo no reconocido — **Con observación**
  Texto: «registra un reclamo en Ayuda > Reclamos > Operación no reconocida». G10-v2-005, para pagos,
  ofrece además la Línea de Atención 24 horas; aquí falta. Propuesta: añadir «o en la Línea de Atención 24 horas» después de la ruta de la app.

- **G10-v2-007** · Débito automático no reconocido — **Aprobado con sugerencia opcional**
  No indica plazo para reclamar ni de respuesta, a diferencia de 005 y 006. Sugerencia: añadir
  «dentro de los 30 días calendario siguientes al cobro; FinAndes Demo responde en hasta 15 días
  hábiles».

- **G10-v2-008** · Mensajes o llamadas sospechosas — **Aprobado** (referencia para alinear G04-v1-002)

## G11 (v2) — G11_pagos_cargos_v2.md

- [x] Metadatos, título y orden de secciones revisados.

- **G11-v2-001** a **G11-v2-007** — **Aprobado**
  (002 y 004 coinciden en la liberación en 7 días hábiles; 007 fija la comisión de 2.5 %, que G14
  debe repetir.)

- **G11-v2-008** · Cargo extra pequeño — **Con observación**
  Texto: «o si hay otro cargo extra que el cliente no reconoce, puede reclamar en Ayuda > Reclamos > Cargo con tarjeta». Contradice G10-v2-005, donde un cargo que el cliente no hizo se trata como fraude: bloquear la tarjeta y reclamar como «Operación no reconocida». 
  Propuesta: «Si no se ha revertido después de ese plazo, puede reclamar en Ayuda > Reclamos > Cargo con tarjeta. Si es un cargo que no reconoce, lo trata como operación no reconocida: bloquea la tarjeta y reclama en Ayuda > Reclamos > Operación no reconocida.»

## G12 (v2) — G12_tarjetas_virtuales_pago_movil_v2.md

- [x] Metadatos, título y orden de secciones revisados.

- **G12-v2-001** . Alcance — **Aprobado**
- **G12-v2-002** · Tarjeta virtual — **Aprobado con sugerencia opcional**
  Sugerencia: añadir "Cada cuenta tiene una sola tarjeta virtual permanente; si el cliente genera una nueva, la anterior se anula. Las tarjetas de un solo uso son aparte y tienen sus propios límites."
  (Coherente con la propuesta de G12-v2-005 y la decisión D8.)

- **G12-v2-003** a **G12-v2-004** — **Aprobado**

- **G12-v2-005** · Tarjeta virtual que no funciona — **Con observación**
  Texto: «puede generar una tarjeta virtual nueva en la app». No aclara si la nueva reemplaza a la
  tarjeta virtual permanente ni qué pasa con la anterior. Propuesta (decisión): «…puede generar una
  tarjeta virtual nueva en la app; al hacerlo, los datos de la anterior quedan anulados.»

- **G12-v2-006** · Apple Pay, Google Pay y otras billeteras móviles — **Aprobado** (coherente con G13-v2-004)

## G13 (v2) — G13_recargas_v2.md

- [x] Metadatos, título y orden de secciones revisados.

- **G13-v2-001** · Alcance — **Con observación**
  Problema: en Perú «recarga» también se entiende como recarga de saldo de celular.
  Propuesta: añadir al final «No incluye recargas de saldo de celular.»
  Relacionado: añadir «recargas de saldo de celular» a la lista de temas fuera de cobertura de
  G05-v2-003.

- **G13-v2-002** · Formas de recargar — **Aprobado con sugerencia opcional**
  Texto: «con una tarjeta de débito de otra entidad». La condición «emitida en Perú y a nombre del
  cliente» solo está en 003. Sugerencia: «con una tarjeta de débito emitida en Perú, de otra entidad».

- **G13-v2-003** · Recarga con tarjeta de débito — **Con observación**
  Problema: el concepto viene de fintechs del Reino Unido (BANKING77) y en Perú se confunde con
  una transferencia. La guía no explica que la recarga la inicia el cliente en la app de FinAndes
  Demo y se cobra a una tarjeta de otro banco, como un pago con tarjeta.
  Propuesta: empezar la sección con «Recargar con tarjeta de débito significa que, desde la app de
  FinAndes Demo, el cliente ingresa los datos de una tarjeta de débito de otro banco y FinAndes
  Demo le cobra el importe a esa tarjeta, como un pago con tarjeta, para abonarlo en su cuenta. Es
  distinto de una transferencia, que se inicia desde el banco de origen con el CCI.» (El resto de
  la sección se mantiene.)

- **G13-v2-004** . Recargar con Apple Pay, Google Pay o un reloj — **Aprobado**

- **G13-v2-005** · Depósito en efectivo o cheque — **Aprobado con sugerencia opcional**
  Depende del horario de agencias que se defina en G04. Sugerencia: «…en cualquier agencia de
  FinAndes Demo, en su horario de atención, presentando…».

- **G13-v2-006**, **007**, **009**, **010** y **011** — **Aprobado**

- **G13-v2-008** · Recarga pendiente — **Con observación**
  Texto: «Las recargas por transferencia siguen los plazos de las transferencias interbancarias.»
  Remite sin dar el dato. Propuesta: «Las recargas por transferencia inmediata pueden tardar hasta una
  hora; las diferidas hechas en día hábil antes de las 15:00 se abonan el mismo día, y las hechas a
  partir de las 15:00, en fin de semana o en feriado, el siguiente día hábil.»

## G14 (v2) — G14_monedas_tipo_cambio_v2.md

- [x] Metadatos, título y orden de secciones revisados.

- **G14-v2-001** a **G14-v2-005** — **Aprobado**
- **G14-v2-006** · Pagos en otras monedas — **Con observación**
  Texto: «Además se suma la comisión por pagos en moneda extranjera.» No da el porcentaje (G11-v2-007:
  2.5 % sobre el importe convertido, solo para monedas distintas de soles y dólares). Propuesta: «Si
  la moneda no es soles ni dólares, además se suma una comisión de 2.5 % sobre el importe convertido.»
- **G14-v2-007** · Retiros en el extranjero — **Con observación**
  Texto: «se suma la tarifa por retiro en el extranjero». No da el monto (G06-v2-005: S/ 15).
  Propuesta: «…se suma la tarifa de S/ 15 por retiro en el extranjero y el cargo propio del cajero,
  si lo hay.»
- **G14-v2-008** · Reclamar el tipo de cambio — **Aprobado**

## G15 (v2) — G15_cuenta_identidad_v2.md

- [x] Metadatos, título y orden de secciones revisados.

- **G15-v2-001** · Alcance — **Aprobado**
- **G15-v2-002** · Requisitos para abrir una cuenta — **Con observación**
  Texto: «hay que ser mayor de 18 años». Igual que G08-v1-007. Propuesta: «tener 18 años o más».
- **G15-v2-003** a **G15-v2-005** — **Aprobado**
- **G15-v2-006** · Problemas para verificar la identidad — **Aprobado con sugerencia opcional**
  Sugerencia: «…puede completar la verificación en una agencia, en su horario de atención, con su
  documento.» (Depende del horario de G04.)
- **G15-v2-007** a **G15-v2-010** — **Aprobado**

## Decisiones nuevas que salen de este borrador

Aprobadas por Marlon (líder) el 12-12-2026. Todos los datos son ficticios. Si algo difiere de
PROMPTS_PENDIENTES.md, manda esta sección.

- **D1 · Plazo de 48 h del retiro pendiente (G02-v2-001):** se cuenta desde el retiro o, si el
  cajero no entregó el dinero, desde el intento de retiro.
- **D2 · Entrega parcial (G02-v2-001):** si el cajero entregó menos dinero del pedido, el cliente
  reclama de inmediato, sin esperar 48 horas.
- **D3 · Corte de las transferencias diferidas (G03-v1-004, G07-v1-008, G13-v2-008):** las hechas en
  día hábil desde las 0:00 hasta antes de las 15:00 se abonan el mismo día; las hechas desde las
  15:00 (incluida), en fin de semana o en feriado, el siguiente día hábil.
- **D4 · Edad mínima (G08-v1-007, G15-v2-002):** «18 años o más» (18 incluidos).
- **D5 · Horario (G04-v1-003, G13-v2-005, G15-v2-006):** agencias de lunes a viernes de 9:00 a 18:00
  y sábados de 9:00 a 13:00; el chat de la app y la Línea de Atención atienden las 24 horas.
- **D6 · Reposición (G01-v2-002, G08-v1-002, G09-v1-002, G10-v2-002):** sin costo. La tarjeta física,
  su renovación, su reenvío y su reposición son sin costo; solo la tarjeta adicional cuesta S/ 15.
- **D7 · Límite diario de compras (G09-v1-003):** S/ 5 000, consultable y reducible en
  Tarjetas > Límites.
- **D8 · Tarjeta virtual permanente (G12-v2-002, G12-v2-005):** una sola por cuenta; generar una
  nueva anula la anterior. Las de un solo uso son aparte, con sus propios límites.
- **D9 · Red de la tarjeta (G08-v1-010):** se nombra como «Visa o Mastercard».
- **D10 · Cajeros (G01-v2-002, G01-v2-003):** FinAndes Demo no tiene cajeros propios; usa la red
  aliada y cajeros de otras redes. Se corrige G01; G06 y G09 no cambian. También se corrigen las
  respuestas del dataset que hablen de cajeros de FinAndes Demo (hoy son 2).
- **D11 · Recargas de celular (G05-v2-003, G13-v2-001):** fuera de cobertura; el asistente lo indica
  y deriva.