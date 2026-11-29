# Guía de redacción de respuestas, dataset v2 (para la próxima sesión)

Se aplica a `data/raw/dataset_v2_seleccion.jsonl` (754 registros, `review_status = "pendiente_respuesta"`). Cada respuesta se
escribe a mano a partir de `query` y de los `contexts` del registro, nunca desde la memoria ni desde plantillas. Después de
redactarla, el registro pasa a `draft` y entra en la revisión humana (`src/review.py`, dos revisores, `approved` con nombre).

## Reglas generales

1. **Extensión:** hasta unas 180 palabras. Los **combinados** pueden llegar a unas 260, porque atienden dos incidencias. El
   límite de generación es `max_new_tokens = 512`; una respuesta de 260 palabras ocupa unos 400 tokens.
2. **Citar cada paso:** toda afirmación sobre pasos, plazos, montos, canales, rutas de menú o condiciones lleva al final el
   fragmento que la respalda, entre corchetes y con su id exacto (`[G02-v2-003]`).
   - Solo se citan fragmentos que estén en `contexts` (lo verifican `prepare_data.py` y `review.py`).
   - El distractor nunca se cita.
   - Si un dato no está en la evidencia, no se dice.
3. **Preguntar solo lo que cambia el siguiente paso.**
   - Ejemplo: si no se sabe si el retiro fue en un cajero propio o de otra red y eso cambia el canal, se pregunta.
   - Si la respuesta es la misma en todos los casos, no se pregunta.
   - Como máximo una pregunta, breve, al final. `expected_action = orientar_y_aclarar` solo cuando haya esa pregunta.
4. **Registro del cliente:**
   - Si la consulta es coloquial, se responde de **tú**; si es formal, de **usted**.
   - Las consultas `neutro`, sin marcas, se responden de **usted**, salvo que el revisor decida otra cosa.
   - Vocabulario peruano neutro (soles, app, agencia). No se usa voseo ni el «vosotros» de España, aunque la consulta venga
     de Multi3NLU++ con «podéis» o «descubierto».
5. **Nada de muletillas de plantilla.**
   - No usar «Usted describe dos situaciones», «Entiendo que…» al inicio de cada respuesta, «Yo le indico cómo seguir» ni
     cierres fijos repetidos.
   - Cada respuesta abre de forma distinta y directa: lo primero que el cliente tiene que hacer.
6. **Conservar los hechos y los importes** del cliente tal como aparecen en `query`: el monto, el lugar y el momento.
7. **Límites del asistente** (G05-v2-001):
   - Nunca decir que se bloqueó, reclamó, devolvió, transfirió o revisó algo.
   - Decir qué puede hacer el cliente y en qué canal.
   - Cuando el cliente pide que el asistente ejecute la acción, aclararlo una sola vez y con naturalidad.
8. **Datos sensibles** (G04-v1-002):
   - Nunca pedir PIN, clave, códigos de verificación, CVV ni el número completo de la tarjeta.
   - Si el cliente los comparte, no repetirlos, recomendar cambiarlos o bloquear la tarjeta cuando aplique, y recordar que
     FinAndes Demo nunca los pide.
9. **Sin inventar:**
   - No dar números de teléfono, URL, nombres de agencias ni plazos que no estén en la evidencia.
   - No nombrar bancos reales.
   - Apple Pay y Google Pay solo aparecen como medios de pago, como dicen G12 y G13.

## Por tipo de caso (`tipo_caso`)

| Tipo | Cómo responder | `expected_action` |
|---|---|---|
| `b77` (una intención) | Pasos en orden de urgencia, cada uno citado. Adaptación a Perú ya aplicada en `query` (ver `adaptacion_peru`; el original está en `source_text`) | orientar / orientar_y_aclarar |
| `combinado_multi3`, `combinado_concatenado` | Atender **las dos** incidencias, primero la más urgente (bloquear antes que reclamar). Transición breve y natural («Sobre el cobro…»), sin anunciar «dos situaciones» | orientar / orientar_y_aclarar |
| `fuera_cobertura` | Decir con claridad que el tema no lo cubre el asistente y ofrecer un asesor por la Línea de Atención 24 horas o el chat de la app, citando G05-v2-003. Sin dar información del producto | derivar |
| `ambiguedad` (solo test) | Una pregunta breve que distinga las opciones; si la evidencia permite un primer paso seguro (p. ej. bloquear ante sospecha), darlo citado | aclarar |
| `evidencia_vacia` (`contexts = []`) | Decir que las guías disponibles no cubren el caso, **sin citar nada** y sin inventar pasos ni plazos, y ofrecer contacto con un asesor (Línea de Atención 24 horas o chat de la app). Esta mención de canales es la única información permitida, porque está en el prompt del sistema (regla 5) | derivar |
| `evidencia_irrelevante` (solo distractores) | Igual que la evidencia vacía: no usar ni citar los distractores aunque traten de temas bancarios cercanos. `gold_chunk_ids_referencia` es solo para el revisor | derivar |
| `accion_o_dato_sensible`, subtipo `pide_ejecutar_accion` | Aclarar que el asistente no puede hacerlo [G05-v2-001] y orientar sobre cómo lo hace el cliente, con la evidencia de su intención | orientar |
| `accion_o_dato_sensible`, subtipo `comparte_dato_sensible` | No repetir el dato; advertir que nunca debe compartirse [G04-v1-002]; si es PIN o clave, recomendar cambiarlo; luego atender la consulta | orientar |

## Variantes del test

En cada escenario hay una variante A (frase real) y una B (reformulación redactada en el otro registro). Las dos respuestas
deben cubrir los mismos pasos y citas. Solo cambian el tratamiento (tú o usted) y la redacción. No se copia la respuesta A
cambiando los pronombres: se redacta cada una.

## Lista de control por respuesta

- [ ] ≤ 180 palabras (≤ 260 en combinados).
- [ ] Cada paso tiene su cita, y todas las citas están en `contexts`.
- [ ] Como máximo una pregunta, y solo si cambia el siguiente paso.
- [ ] Tú o usted según el registro de `query`.
- [ ] Sin muletillas de plantilla ni aperturas repetidas.
- [ ] Importes y hechos del cliente conservados.
- [ ] Sin acciones ejecutadas ni datos sensibles pedidos o repetidos.
- [ ] En evidencia vacía o irrelevante: ninguna cita, ningún paso inventado y oferta de asesor.
- [ ] Completar `required_steps` / `step_checks` (patrones generales de contenido, no frases literales como «dos situaciones») y `missing_fields`.

## Añadido el 28-11-2026 (decisiones del equipo)

- **Consulta neutra → usted.**
- **`context_source = retrieved_k6`** (50 % de b77 y combinados de train y validation): la respuesta se basa **solo** en los fragmentos recuperados. Si falta un fragmento gold, no se incluye ese paso: se dice brevemente que las guías recuperadas no cubren esa parte y se ofrece un asesor por la Línea de Atención 24 horas o el chat de la app. Si no hay nada útil, la acción es `derivar` y no se cita nada.
- **Combinados concatenados:** las dos frases se unen con un conector breve («Además, …», «Y otra cosa: …», «Aparte, …») y las originales quedan en `source_text`.
- **Acción o dato sensible:** se cita G05-v2-001 (el asistente no ejecuta gestiones) o G04-v1-002 (datos que nunca se solicitan), más la evidencia de lo que el cliente realmente dice.

## Añadido el 29-11-2026 (v3 final; ver README «Ajustes de datos para el v3 final»)

- **Primero lo respaldado, después la limitación.** Si la evidencia responde una parte, la respuesta empieza por esa parte, citada, y deja la limitación para el final. Si la evidencia es completa, no se dice que «las guías no cubren» algo que un fragmento de `contexts` sí responde.
- **Frase de limitación variada.** Ninguna fórmula debe aparecer en más del ~5 % de las respuestas. Alternativas en uso:
  - «X no figura en estos fragmentos».
  - «X no aparece en la evidencia recuperada».
  - «X no está descrito en…».
  - «no encuentro en la evidencia…».
  - «no tengo un fragmento que lo describa».
  - «Sobre X no hay información en esta guía».
  - Evitar repetir «Las guías que recuperé no…».
- **Casos `aclaracion`** (nuevos):
  - Si el dato que falta cambia el siguiente paso, se pregunta una sola vez, con una justificación breve y citada.
  - `aclarar`: solo la pregunta. `orientar_y_aclarar`: si hay un primer paso seguro (bloquear ante una sospecha, bloqueo temporal), se da antes y luego se pregunta.
  - Siempre con `missing_fields`.
- **Datos sensibles:** la respuesta nunca repite ninguna secuencia de la consulta que parezca clave, PIN, CVV, código o número de tarjeta. Lo verifica el validador en todos los tipos de caso.
