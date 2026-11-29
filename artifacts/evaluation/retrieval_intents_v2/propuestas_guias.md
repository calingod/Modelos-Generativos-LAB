> **Estado (28-11-2026, tras la decisión del equipo):** aplicadas 1 (Apple Pay y Google Pay nombrados como medios de pago), 2, 4, 5, 6, 8 y 10,
> más el ajuste de G01, G02 y G06 para card_swallowed y cajeros_efectivo (regla de versiones: v1 archivada en data/archive/corpus/).
> La 3 **no se aplicó**: G07-006 responde las frases de tarifa genérica de transferencia y SWIFT (21/40 en test, 53/111 en train), pero no
> las de costo de recibir o recargar por transferencia (18/40 en test). La 7 no se cambia. Nueva medición con las mismas 760 frases: README,
> sección «Buscador por intención», y comparacion_antes_despues.json. La versión de abajo es la original, conservada como historial (copia en antes_ajuste/).

# Buscador por intención (28-11-2026): 10 peores intenciones y propuestas

Configuración analizada: dense k=6 (E5 multilingual-e5-small @614241f, 107 fragmentos). 10 frases por intención,
tomadas del split test de BANKING77-es (`frases_usadas.csv`). Detalle por frase en `detalle.jsonl`.
**Ninguna propuesta está aplicada**: requieren decisión del equipo y, si se aplican, volver a construir el índice y repetir esta evaluación.

| # | Intención | Guía | Acierto de guía@6 | Recall de sección@6 | Diagnóstico | Tipo de fallo |
|---|---|---|---|---|---|---|
| 1 | apple_pay_or_google_pay | G12 | 0.0 | 0.0 | En BANKING77 estas frases preguntan si se puede **recargar** con Apple Pay, Google Pay o el reloj. G12-v1-006 solo explica cómo agregar la tarjeta a la billetera y no menciona recargas ni relojes | Ontología + redacción |
| 2 | cash_withdrawal_not_recognised | G10 | 0.3 | 0.0 | «Retiro que no hice» atrae a G02 (retiro sin efectivo) y a G06-003 (retiro rechazado). G10-v1-005 mezcla pagos y retiros no reconocidos y su título no dice «retiro» | Redacción (la sección mezcla temas) |
| 3 | top_up_by_bank_transfer_charge | G13 | 0.5 | 0.4 | La mitad de las frases son «¿cobran por una transferencia?» o «¿hacen SWIFT?». G07-v1-006 las responde bien | Gold demasiado estrecho / rótulo ruidoso |
| 4 | wrong_exchange_rate_for_cash_withdrawal | G14 | 0.5 | 0.4 | Las frases dicen «tasa de cambio» y «cajero», pero G14 dice «tipo de cambio». Con esas palabras, G06 (cajeros) gana | Redacción (falta sinónimo) |
| 5 | balance_not_updated_after_cheque_or_cash_deposit | G13 | 0.6 | 0.2 | La mitad de las frases son sobre **cheques**; G13-v1-004 trata solo el efectivo y «no acepta cheques» está en otra sección (G13-002) | Redacción |
| 6 | country_support | G15 | 0.6 | 0.25 | «No vivo en EE. UU./Reino Unido, ¿puedo obtener una tarjeta?» va a G08 (obtener tarjeta). G15-003 no habla de «obtener una tarjeta» | Redacción |
| 7 | declined_transfer | G07 | 0.6 | 0.35 | 4 de 10 frases son en realidad **pagos con tarjeta rechazados** (ruido de rótulo de BANKING77); van a G09-003, que es la respuesta correcta | Rótulo ruidoso |
| 8 | extra_charge_on_statement | G11 | 0.7 | 0.6 | Las frases genéricas («tarifa adicional en mi estado de cuenta», «transacción de $1 no revertida») no encuentran G11-008, cuyo título es «Cargo de verificación» | Redacción |
| 9 | card_swallowed | G01 | 0.8 | 0.3 | Recupera G01-004 y G01-003, pero casi nunca G01-002 («Bloqueo inmediato» no menciona el cajero). Hay fallos hacia G10 (tarjeta perdida) | Redacción de G01, que **no se puede tocar** |
| 10 | top_up_by_card_charge | G13 | 0.8 | 0.3 | «¿Hay cargos por recargar con tarjetas de EE. UU.?» va a G11 (cargos). G13-005 no menciona tarjetas extranjeras | Redacción |

## Tres casos en detalle (dense k=6)

**1. apple_pay_or_google_pay**: frase «¿Puedo usar Apple Pay para recargar?»
- Recuperado: G13-v1-002, G13-v1-010, G11-v1-005, G13-v1-007, G13-v1-006, G13-v1-003
- Esperado: G12-v1-006 (Billeteras móviles)
- Propuesta: añadir a G13 una sección «Recargar con billetera móvil o reloj» con el texto «La cuenta no se puede recargar desde una billetera móvil ni desde un reloj inteligente; la billetera del teléfono o del reloj solo sirve para pagar con la tarjeta de FinAndes Demo. Para recargar use las formas descritas en esta guía.»
- En la ontología, añadir esa sección a `secciones` de apple_pay_or_google_pay. Opcional: que G12-v1-006 diga «billetera del teléfono o del reloj inteligente».
- Decisión del equipo: ¿se nombran Apple Pay y Google Pay? Son marcas reales, aunque no son bancos. Hoy las guías no las nombran.

**2. cash_withdrawal_not_recognised**: frase «Veo un retiro de efectivo que no realicé.»
- Recuperado: G06-v1-003 (Retiro rechazado), G02-v1-002, G02-v1-001, G06-v1-001, G02-v1-005, G02-v1-003
- Esperado: G10-v1-005 (Operaciones no reconocidas)
- Propuesta: dividir G10-v1-005 en dos secciones:
  - «Pago con tarjeta no reconocido»;
  - «Retiro de efectivo no reconocido», con el texto «Si en la app aparece un retiro de efectivo que el cliente no hizo, un retiro extraño o no autorizado, lo trata como fraude: bloquea la tarjeta y registra el reclamo en Ayuda > Reclamos > Operación no reconocida… No es lo mismo que un retiro en el que el cajero no entregó el dinero.»
- Ojo: dividir la sección cambia los chunk_id de G10-006 y G10-007. Como G10 es nueva y no la cita ningún registro, ahora es el momento de hacerlo.

**3. wrong_exchange_rate_for_cash_withdrawal**: frase «La tasa de cambio que me diste para mi retiro de efectivo es incorrecta.»
- Recuperado: G06-v1-003, G07-v1-003, G06-v1-006, G02-v1-001, G06-v1-004, G06-v1-001
- Esperado: G14-v1-006 y G14-v1-007
- Propuesta: escribir «tipo de cambio (tasa de cambio)» en G14-004, 006 y 007, y separar G14-006 en «Pagos con tarjeta en otras monedas» y «Retiros en cajeros del extranjero: tipo de cambio». En BANKING77-es, las 1047 frases de las intenciones de monedas usan «tasa de cambio» 126 veces y «tipo de cambio» 241; las guías solo usan la segunda.
- En la ontología: añadir G06-v1-006 a las secciones gold, porque responde la parte de la comisión.

## Resto de propuestas (breves)
- **top_up_by_bank_transfer_charge**: no cambiar la guía. Añadir G07-v1-006 a las secciones gold, porque las frases de «tarifa de transferencia» y «SWIFT» son legítimas para G07. Alternativa: medir esta intención solo con frases que mencionen «recarga».
- **balance_not_updated_after_cheque_or_cash_deposit**: renombrar G13-v1-004 a «Recarga en efectivo o cheque que no aparece» y añadir «FinAndes Demo no recibe depósitos con cheque; si depositó un cheque, consulte con la entidad que lo emitió».
- **country_support**: renombrar G15-v1-003 a «Vivir fuera de Perú: abrir cuenta y obtener tarjeta» y añadir «Si vive fuera de Perú no puede solicitar una tarjeta ni abrir una cuenta».
- **declined_transfer**: no cambiar la guía. El rótulo de BANKING77 mezcla rechazos de pagos con tarjeta. Opciones: añadir G09-v1-003 al gold, o filtrar esas frases al construir el test.
- **extra_charge_on_statement**: renombrar G11-v1-008 a «Cargo extra pequeño en el estado de cuenta» y mencionar «cargo adicional», «tarifa adicional» y «no se ha revertido».
- **card_swallowed**: G01 no se modifica (sus chunk_id ya se usan). El recall de sección queda limitado por G01-002. Se acepta la limitación y se documenta.
- **top_up_by_card_charge**: en G13-v1-005 decir «Las tarjetas emitidas en el extranjero no se aceptan para recargar, así que no tienen tarifa».

## Observaciones generales
- `doc` (2 guías completas) recupera de media 15,9 fragmentos, frente a los ~12 del corpus anterior, y acierta la guía menos que dense k=6 (0,808 frente a 0,905). Cuando falla, deja fuera la guía correcta entera. Con 15 guías ya no es una buena opción. Se mantiene **dense k=6**.
- Las familias más débiles son cajeros_efectivo (recall de sección 0,39) y transferencias (0,62). Comparten vocabulario («retiro», «transferencia», «cargo») entre G01/G02/G06 y G03/G07. Las de mejor resultado son problemas_uso_tarjeta y cuenta_identidad.
- Varias frases de BANKING77 hablan de libras, euros o el Reino Unido. Para el test nuevo conviene adaptarlas a Perú (como en el test independiente v1) y excluir las 760 frases de `frases_usadas.csv`.
