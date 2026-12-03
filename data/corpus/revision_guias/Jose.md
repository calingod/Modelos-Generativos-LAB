# Revisión de guías — Jose (R2)

**Revisor:** Jose Saldaña  
**Fecha:** 2026-12-03 (America/Lima)  
**Rama:** `revision/jose-r2`

Revisión asistida del corpus vigente G01–G15, registrada en el archivo personal solicitado por el líder. Se revisaron las 107 secciones; esta es únicamente la revisión de Jose, no el acuerdo de dos revisores ni la aprobación final del corpus. No se editaron guías, metadatos originales, ontología, hojas maestras ni archivos de otros integrantes. La alineación de 30 filas de BANKING77 queda fuera de esta revisión porque corresponde a Alonso.

Cada entrada «Aprobado» indica que no se encontró un problema en esa sección con la evidencia del repositorio. Las observaciones son propuestas para el equipo, no cambios ya aplicados. Las decisiones de política no documentadas se señalan como pendientes.

**Resultado:** 94 secciones aprobadas y 13 con observaciones.

## Comprobaciones generales

- Se contrastaron claridad y autonomía de cada sección, alcance del asistente, canales, datos sensibles, coherencia entre guías y plausibilidad interna de montos, comisiones, límites y plazos ficticios. No se investigaron condiciones de bancos reales ni normativa externa.
- Los 15 encabezados de metadatos identifican una fintech ficticia y mantienen `reviewer: pendiente`. Títulos, versiones y número de secciones coinciden con la hoja de revisión vigente. No se encontró un banco real, una ley o una norma citada en las guías. Apple Pay y Google Pay son marcas expresamente permitidas por la lista del equipo, solo para pagos.
- Ninguna sección solicita que el cliente entregue PIN, clave, CVV, códigos o número completo de tarjeta al asistente. Crear o digitar el PIN en la app/cajero y validar identidad en los canales oficiales se distinguen de compartir esos datos por chat. G12-v2-006 exige no compartir el código de billetera.
- La plausibilidad revisada es la del producto académico: no certifica que sus políticas, precios o plazos existan en una entidad real.

## Cruces entre guías

| Comprobación | Resultado |
|---|---|
| Reposición: G01, G08, G09, G10 | Coinciden en 5 a 7 días hábiles. G08 también fija reporte si la entrega supera 7 días hábiles. |
| Reclamos: G02, G10, G14 | Coinciden en respuesta de hasta 15 días hábiles. G02 cuenta desde el registro; G10 agrega 30 días calendario para reclamar operaciones no reconocidas. Son plazos distintos, no contradictorios. |
| Reembolso G11 frente a reclamos | Hasta 10 días hábiles desde que el comercio procesa el reembolso es un proceso distinto del reclamo de 15 días; no se confundieron. |
| Retiro pendiente G02 | Hasta 48 horas; falta precisar el inicio del cómputo. Véase G02-v2-001. |
| Devolución de transferencia y verificación | G03 fija hasta 2 días hábiles para devolver un rechazo de destino; G15 fija hasta 2 días hábiles para verificar identidad. Procesos diferentes. |
| Horarios G03/G07 | Coinciden después de las 15:00 y en días no hábiles; falta regla antes/al corte. |
| Comisión G11/G14 | G11 fija 2.5 % sobre el importe convertido en monedas distintas de soles/dólares; G14 necesita explicitarlo para evitar ambigüedad. |
| Retiro extranjero G06/G14 | G06 fija S/ 15; G14 no da otro monto, pero requiere incluirlo para ser autosuficiente. |
| Cheques G05/G13 | G13 declara que no se aceptan; G05 los excluye de cobertura. Esa negativa y las alternativas de recarga no implican tramitar o aceptar cheques. |
| Billeteras G12/G13 | Coinciden: Apple Pay y Google Pay sirven para pagar, no para recargar. |
| Capacidad y canales G04/G05 | El cliente o personal autenticado hace las gestiones; el asistente orienta. La coordinación institucional de G01-v2-004 no es una promesa de ejecución por el asistente. |

## Revisión por sección

### G01 (v2) — `G01_tarjeta_retenida_v2.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G01-v2-001 · Qué hacer si el cajero se tragó la tarjeta — Aprobado.** Sin observaciones.
- **G01-v2-002 · ¿Se puede recuperar la tarjeta que se quedó en el cajero? — Aprobado.** Sin observaciones.
- **G01-v2-003 · Cómo reportar la tarjeta retenida en el cajero — Aprobado.** Sin observaciones.
- **G01-v2-004 · Cajero de otro banco que se quedó con la tarjeta — Aprobado.** Sin observaciones.
- **G01-v2-005 · Personas que ofrecen ayuda junto al cajero — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

### G02 (v2) — `G02_retiro_sin_efectivo_v2.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G02-v2-001 · Retiro de efectivo que aparece como pendiente — Con observación.**  
  G02-v2-001 · Problema: Se indica reversión en hasta 48 horas sin precisar desde qué momento se cuentan. Tampoco se explicita si la espera se limita al retiro pendiente sin entrega, para distinguirlo del retiro incompleto de las secciones siguientes. · Propuesta: Precisar el inicio del cómputo de 48 horas y que esta regla corresponde al estado pendiente sin entrega; mantener el canal y los datos del reclamo de G02-v2-002/003 para los demás casos. Pendiente: el equipo debe confirmar el inicio del plazo; no se inventa.
- **G02-v2-002 · El cajero no dio el dinero o dio menos: datos para el reclamo — Aprobado.** Sin observaciones.
- **G02-v2-003 · Dónde reclamar un retiro no entregado o incompleto — Aprobado.** Sin observaciones.
- **G02-v2-004 · Plazo de respuesta del reclamo por retiro — Aprobado.** Sin observaciones.
- **G02-v2-005 · Lo que el asistente no puede hacer con un reclamo de retiro — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

### G03 (v1) — `G03_transferencia_pendiente.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G03-v1-001 · Alcance — Aprobado.** Sin observaciones.
- **G03-v1-002 · Transferencias entre cuentas FinAndes Demo — Aprobado.** Sin observaciones.
- **G03-v1-003 · Transferencias interbancarias inmediatas — Aprobado.** Sin observaciones.
- **G03-v1-004 · Transferencias interbancarias diferidas — Con observación.**  
  G03-v1-004 · Problema: Solo se define el abono de las transferencias diferidas posteriores a las 15:00 o realizadas en días no hábiles. No se indica cuándo se abonan las anteriores a esa hora ni qué ocurre exactamente a las 15:00. · Propuesta: Completar la regla de los ciclos para ambos lados de la hora de corte. Pendiente: el repositorio no establece el plazo anterior al corte ni la inclusión de las 15:00; debe decidirlo el equipo.
- **G03-v1-005 · Datos para el reporte — Aprobado.** Sin observaciones.
- **G03-v1-006 · Transferencias rechazadas — Aprobado.** Sin observaciones.
- **G03-v1-007 · Canal de reporte — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

### G04 (v1) — `G04_canales_y_seguridad.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G04-v1-001 · Canales oficiales — Aprobado.** Sin observaciones.
- **G04-v1-002 · Datos que nunca se solicitan — Aprobado.** Sin observaciones.
- **G04-v1-003 · Atención humana — Aprobado.** Sin observaciones.
- **G04-v1-004 · Sospecha de fraude — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

### G05 (v2) — `G05_alcance_asistente_v2.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G05-v2-001 · Capacidades del asistente — Aprobado.** Sin observaciones.
- **G05-v2-002 · Temas cubiertos — Aprobado.** Sin observaciones.
- **G05-v2-003 · Temas fuera de cobertura — Aprobado.** Sin observaciones.
- **G05-v2-004 · Evidencia insuficiente — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

### G06 (v2) — `G06_cajeros_efectivo_v2.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G06-v2-001 · Qué cajeros aceptan la tarjeta y dónde retirar efectivo — Aprobado.** Sin observaciones.
- **G06-v2-002 · Retiro rechazado en el cajero — Aprobado.** Sin observaciones.
- **G06-v2-003 · Límite diario de retiro — Aprobado.** Sin observaciones.
- **G06-v2-004 · Tarifas por retirar efectivo en Perú — Aprobado.** Sin observaciones.
- **G06-v2-005 · Tarifas por retirar efectivo en el extranjero — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

### G07 (v1) — `G07_transferencias_operaciones.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G07-v1-001 · Alcance — Aprobado.** Sin observaciones.
- **G07-v1-002 · Cancelar una transferencia — Aprobado.** Sin observaciones.
- **G07-v1-003 · Transferencia que no se pudo enviar — Con observación.**  
  G07-v1-003 · Problema: Para un rechazo de la entidad de destino después del débito, remite al plazo de otra guía sin incluirlo; el fragmento no permite responder por sí solo. · Propuesta: Añadir: «Si la entidad de destino rechazó la transferencia después del débito, el importe vuelve a la cuenta de origen en hasta 2 días hábiles», de acuerdo con G03-v1-006. Mantener la distinción respecto del error al enviar sin débito.
- **G07-v1-004 · Destinatario no permitido — Aprobado.** Sin observaciones.
- **G07-v1-005 · Límites de transferencia — Aprobado.** Sin observaciones.
- **G07-v1-006 · Comisiones por transferencia — Aprobado.** Sin observaciones.
- **G07-v1-007 · Recibir dinero — Aprobado.** Sin observaciones.
- **G07-v1-008 · Dinero recibido que no aparece — Con observación.**  
  G07-v1-008 · Problema: Al repetir los plazos de transferencias diferidas, reproduce la falta de una regla para las enviadas antes de las 15:00 y para la hora de corte exacta. · Propuesta: Actualizar esta sección junto con G03-v1-004 después de que el equipo defina los ciclos. No afirmar un abono el mismo día sin esa definición. Pendiente de decisión del equipo.
- **G07-v1-009 · Pasar dinero a la cuenta — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

### G08 (v1) — `G08_obtencion_tarjeta.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G08-v1-001 · Alcance — Aprobado.** Sin observaciones.
- **G08-v1-002 · Solicitar la tarjeta física — Aprobado.** Sin observaciones.
- **G08-v1-003 · Plazo de entrega y seguimiento — Aprobado.** Sin observaciones.
- **G08-v1-004 · Tarjeta que no llega — Aprobado.** Sin observaciones.
- **G08-v1-005 · Activar la tarjeta — Aprobado.** Sin observaciones.
- **G08-v1-006 · PIN de una tarjeta nueva — Aprobado.** Sin observaciones.
- **G08-v1-007 · Tarjeta adicional — Con observación.**  
  G08-v1-007 · Problema: «Familiares mayores de 18 años» no deja inequívoco si alguien que ya cumplió 18 puede obtener una adicional; la misma ambigüedad aparece en G15-v2-002. No dice que se admitan menores, por lo que el ejemplo del mensaje del líder no es un hallazgo actual. · Propuesta: Confirmar una edad mínima única. Si incluye a quienes tienen 18, usar «familiares de 18 años o más» en ambas guías; si los excluye, indicar expresamente la edad mínima decidida. Pendiente: confirmar la política ficticia.
- **G08-v1-008 · Tarjeta por vencer — Aprobado.** Sin observaciones.
- **G08-v1-009 · Volver a usar una tarjeta encontrada — Aprobado.** Sin observaciones.
- **G08-v1-010 · Red de la tarjeta — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

### G09 (v1) — `G09_uso_tarjeta.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G09-v1-001 · Alcance — Aprobado.** Sin observaciones.
- **G09-v1-002 · Tarjeta que no funciona — Aprobado.** Sin observaciones.
- **G09-v1-003 · Pago con tarjeta rechazado — Aprobado.** Sin observaciones.
- **G09-v1-004 · Pagos sin contacto — Aprobado.** Sin observaciones.
- **G09-v1-005 · Dónde se acepta la tarjeta — Aprobado.** Sin observaciones.
- **G09-v1-006 · PIN bloqueado — Aprobado.** Sin observaciones.
- **G09-v1-007 · Cambiar el PIN — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

### G10 (v2) — `G10_seguridad_fraude_v2.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G10-v2-001 · Alcance — Aprobado.** Sin observaciones.
- **G10-v2-002 · Tarjeta perdida o robada — Aprobado.** Sin observaciones.
- **G10-v2-003 · Teléfono perdido o robado — Aprobado.** Sin observaciones.
- **G10-v2-004 · Tarjeta comprometida — Aprobado.** Sin observaciones.
- **G10-v2-005 · Pago con tarjeta no reconocido — Aprobado.** Sin observaciones.
- **G10-v2-006 · Retiro de efectivo no reconocido — Con observación.**  
  G10-v2-006 · Problema: Indica bloquear la tarjeta pero no cómo hacerlo. El canal alternativo de reclamo por Línea de Atención, presente para compras no reconocidas, tampoco se especifica para retiros: recuperada sola, la sección deja incompleta la orientación. · Propuesta: Incluir el bloqueo inmediato en la app, Tarjetas > Bloquear tarjeta, o en la Línea de Atención 24 horas, respaldado por G04-v1-004 y G10-v2-002. Mantener el reclamo por app ya descrito. Pendiente: confirmar si la Línea también registra reclamos de retiros antes de añadir esa opción.
- **G10-v2-007 · Débito automático no reconocido — Aprobado.** Sin observaciones.
- **G10-v2-008 · Mensajes o llamadas sospechosas — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

### G11 (v2) — `G11_pagos_cargos_v2.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G11-v2-001 · Alcance — Aprobado.** Sin observaciones.
- **G11-v2-002 · Pago con tarjeta pendiente — Aprobado.** Sin observaciones.
- **G11-v2-003 · Pago revertido — Aprobado.** Sin observaciones.
- **G11-v2-004 · Cobro duplicado — Aprobado.** Sin observaciones.
- **G11-v2-005 · Pedir un reembolso — Aprobado.** Sin observaciones.
- **G11-v2-006 · Reembolso que no aparece — Aprobado.** Sin observaciones.
- **G11-v2-007 · Comisiones por pagos con tarjeta — Aprobado.** Sin observaciones.
- **G11-v2-008 · Cargo extra pequeño en el estado de cuenta — Con observación.**  
  G11-v2-008 · Problema: Ante «otro cargo extra que el cliente no reconoce» envía a Cargo con tarjeta, mientras G10-v2-005 manda un pago o compra no autorizado a Operación no reconocida y exige bloquear primero. Falta separar el cargo de verificación de un posible fraude. · Propuesta: Mantener Cargo con tarjeta para una verificación identificada que no se revirtió en hasta 5 días hábiles. Para un pago con tarjeta que el cliente no realizó, indicar bloqueo y reclamo por Operación no reconocida, con los plazos de G10-v2-005. Aclarar el tipo de cargo cuando no se pueda distinguir.

Revisión individual: Jose Saldaña (R2).

### G12 (v2) — `G12_tarjetas_virtuales_pago_movil_v2.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G12-v2-001 · Alcance — Aprobado.** Sin observaciones.
- **G12-v2-002 · Tarjeta virtual — Aprobado.** Sin observaciones.
- **G12-v2-003 · Tarjeta virtual de un solo uso — Aprobado.** Sin observaciones.
- **G12-v2-004 · Límites de las tarjetas de un solo uso — Aprobado.** Sin observaciones.
- **G12-v2-005 · Tarjeta virtual que no funciona — Con observación.**  
  G12-v2-005 · Problema: Si el rechazo persiste, recomienda generar una tarjeta virtual nueva sin distinguir una permanente de una de un solo uso. G12-v2-002 describe una tarjeta incluida y G12-v2-003 solo documenta la generación de desechables; no queda definido el reemplazo de la permanente. · Propuesta: Separar ambos tipos: para una de un solo uso, remitir a la generación descrita en G12-v2-003 y a los límites de G12-v2-004; para la permanente, pedir al equipo que defina el procedimiento de reemplazo o derivar a un asesor mientras no esté documentado. No inventar un menú.
- **G12-v2-006 · Apple Pay, Google Pay y otras billeteras móviles — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

### G13 (v2) — `G13_recargas_v2.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G13-v2-001 · Alcance — Aprobado.** Sin observaciones.
- **G13-v2-002 · Formas de recargar — Con observación.**  
  G13-v2-002 · Problema: Para recargar por transferencia pide usar el CCI, pero no explica dónde encontrarlo; depende de otra guía para completar ese paso. · Propuesta: Añadir que el CCI se encuentra en la app, en Cuenta > Datos de la cuenta, conforme a G07-v1-007. Mantener las tres formas válidas y la no aceptación de cheques.
- **G13-v2-003 · Recarga con tarjeta de débito — Aprobado.** Sin observaciones.
- **G13-v2-004 · Recargar con Apple Pay, Google Pay o un reloj — Aprobado.** Sin observaciones.
- **G13-v2-005 · Depósito en efectivo o cheque que no aparece — Aprobado.** Sin observaciones.
- **G13-v2-006 · Costos de recarga — Aprobado.** Sin observaciones.
- **G13-v2-007 · Límites de recarga — Aprobado.** Sin observaciones.
- **G13-v2-008 · Recarga pendiente — Con observación.**  
  G13-v2-008 · Problema: La frase «siguen los plazos de las transferencias interbancarias» no incluye esos plazos. El fragmento permite orientar la recarga con tarjeta, pero no responder cuánto tarda la recarga por transferencia sin recuperar G03. · Propuesta: Incluir los pocos minutos y hasta una hora en alta demanda para inmediatas (G03-v1-003), y el siguiente día hábil para diferidas posteriores a las 15:00 o en día no hábil (G03-v1-004). Dejar pendiente la regla anterior/al corte hasta que el equipo la defina, sin inventarla.
- **G13-v2-009 · Recarga fallida — Aprobado.** Sin observaciones.
- **G13-v2-010 · Recarga revertida — Aprobado.** Sin observaciones.
- **G13-v2-011 · Recarga automática — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

### G14 (v2) — `G14_monedas_tipo_cambio_v2.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G14-v2-001 · Alcance — Aprobado.** Sin observaciones.
- **G14-v2-002 · Monedas disponibles — Aprobado.** Sin observaciones.
- **G14-v2-003 · Cambiar soles y dólares en la app — Aprobado.** Sin observaciones.
- **G14-v2-004 · Tipo de cambio o tasa de cambio — Aprobado.** Sin observaciones.
- **G14-v2-005 · Costo del cambio de moneda — Aprobado.** Sin observaciones.
- **G14-v2-006 · Pagos con tarjeta en otras monedas: tasa de cambio — Con observación.**  
  G14-v2-006 · Problema: Habla de «comisión por pagos en moneda extranjera» sin monto ni base, y podría interpretarse que incluye dólares. G11-v2-007 excluye soles y dólares y fija 2.5 % solo para otras monedas. · Propuesta: Sustituir esa frase por «Los pagos en monedas distintas de soles y dólares tienen una comisión de 2.5 % sobre el importe convertido; los pagos en soles o dólares no tienen comisión de FinAndes Demo», conservando la regla de conversión de la red.
- **G14-v2-007 · Retiros en cajeros del extranjero: tasa de cambio — Con observación.**  
  G14-v2-007 · Problema: Menciona una tarifa por retiro en el extranjero sin cuantificarla; G06-v2-005 sí fija S/ 15. El fragmento no es autosuficiente para explicar el costo. · Propuesta: Indicar expresamente S/ 15 por retiro, además de la conversión y el cargo del cajero si lo hubiera, de acuerdo con G06-v2-005. Conservar la diferencia entre tarifa y tasa de cambio.
- **G14-v2-008 · Reclamar el tipo de cambio aplicado — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

### G15 (v2) — `G15_cuenta_identidad_v2.md`

Metadatos, título y orden: revisados; sin observaciones.

- **G15-v2-001 · Alcance — Aprobado.** Sin observaciones.
- **G15-v2-002 · Requisitos para abrir una cuenta — Con observación.**  
  G15-v2-002 · Problema: «Mayor de 18 años» junto a «no se abren cuentas a menores» deja ambiguo el caso de quien tiene exactamente 18. El mismo término aparece para familiares en G08-v1-007. · Propuesta: Confirmar la edad mínima ficticia y escribirla de manera inequívoca en ambas secciones. Si incluye los 18, usar «tener 18 años o más». Pendiente de confirmación del equipo; no se toma una regla legal externa como política del producto.
- **G15-v2-003 · Vivir fuera de Perú: abrir cuenta y obtener tarjeta — Aprobado.** Sin observaciones.
- **G15-v2-004 · Verificar la identidad — Aprobado.** Sin observaciones.
- **G15-v2-005 · Por qué se verifica la identidad — Aprobado.** Sin observaciones.
- **G15-v2-006 · Problemas para verificar la identidad — Aprobado.** Sin observaciones.
- **G15-v2-007 · Origen de fondos — Aprobado.** Sin observaciones.
- **G15-v2-008 · Actualizar datos personales — Aprobado.** Sin observaciones.
- **G15-v2-009 · Clave de la app olvidada — Aprobado.** Sin observaciones.
- **G15-v2-010 · Cerrar la cuenta — Aprobado.** Sin observaciones.

Revisión individual: Jose Saldaña (R2).

## Cobertura de intenciones

Se contrastaron las 77 entradas de `data/ontology/intents_map.csv` con las secciones vigentes: 76 marcadas en alcance y `verify_top_up` fuera de alcance. Todas sus referencias resuelven a secciones existentes; ninguna intención en alcance tiene su lista de secciones vacía. Esta comprobación estructural no demuestra que todas las frases de cada intención estén bien etiquetadas.

La revisión textual confirma cobertura temática de las familias, con límites concretos: transferencias nacionales, recargas admitidas, soles/dólares y los demás supuestos explícitos. Consultas sobre otros productos o supuestos no documentados no se consideran cubiertas solo por compartir una etiqueta. En particular, la recarga automática de G13-v2-011 está documentada por saldo mínimo, no por intervalos temporales.

Quedan para confirmación semántica del equipo los mapeos que el propio README califica de discutibles: `get_physical_card` a PIN de tarjeta nueva, consultas de cheques agrupadas en recargas, tarjetas/monedas admitidas y el uso de billeteras para recargar. Adicionalmente, G08-v1-009 cubre reutilizar una tarjeta encontrada: conviene confirmar que ese alcance representa las consultas etiquetadas `card_linking`. Estas son dudas sobre alcance semántico, no errores comprobados de traducción. No se revisó la muestra de alineación de Alonso ni se cambiaron etiquetas.

## Pendientes para el equipo

- Definir el inicio de las 48 horas de G02 y los ciclos antes/al corte de las 15:00 de G03/G07.
- Confirmar la inclusión de quienes tienen exactamente 18 años y unificar G08/G15.
- Precisar el reemplazo de tarjeta virtual permanente y el canal alternativo para reclamar retiros no reconocidos.
- Resolver la separación entre cargo temporal identificado y pago no autorizado en G11/G10; completar los fragmentos que dependen de otras guías.
- Discutir las propuestas con el otro revisor. Si se aprueba modificar una guía, corresponde al equipo aplicar su regla de versiones y las actualizaciones posteriores; no se ejecutaron en esta revisión.

Los ejemplos del líder (menores en G08, 10 días en G08, bancos o normas reales) se comprobaron como ejemplos: no se copiaron como defectos existentes.
