# Ajuste de k y modo del buscador · recomendación (12-12-2026)

Script: `comparar_k.py` (salida completa en `resultados.json` y `tabla.md`; corrida en `stdout.log`).
`stdout_corrida1_tokens_erroneos.log` es una primera corrida con las mismas cifras de recuperación, pero el conteo de tokens
salió mal (contaba las claves del dict de transformers 5). Se descartó. **No se usó `data/processed/test.jsonl`.**

Conjuntos: 760 frases de BANKING77-es (acierto de guía y recall de sección), validation (108 registros, de ellos 8 combinados) y
12 casos de control (11 con gold mínimo). Tokens: prompt completo de Qwen con la evidencia recuperada en validation, y prompt +
respuesta de referencia (= longitud de entrenamiento; límite `max_length` 1536).

## Tabla resumida (sin anclas / con anclas donde cambia)

| Config | 760: guía | 760: sección | Val: recall | Combinados: recall | Control: gold mín. | Prompt medio (máx) | Prompt + ref. máx | ≤ 1536 |
|---|---|---|---|---|---|---|---|---|
| dense k=4 (demo anterior) | 0.909 | 0.683 | 0.587 | 0.271 | 5/11 | 732 (871) | 1052 | sí |
| dense k=6 (evaluación v3b) | 0.946 | 0.762 | 0.636 | 0.375 | 5/11 | 935 (1110) | 1291 | sí |
| dense k=8 | 0.964 | 0.804 | 0.670 | 0.463 | 6/11 | 1142 (1334) | 1486 | sí |
| dense k=10 | 0.964 | 0.833 | 0.697 | 0.512 | 8/11 | 1347 (1552) | 1719 | **no** |
| hybrid k=8 | 0.929 | 0.771 | 0.714 | 0.617 | 9/11 | 1150 (1395) | 1562 | **no** |
| multi k=6 | 0.945 | 0.756 | 0.654 | 0.696 | 7/11 | 931 (1076) | 1256 | sí |
| multi k=8 | 0.961 | 0.796 | 0.687 | 0.762 | 8/11 | 1137 (1334) | 1494 | sí |
| multi k=10 | 0.963 | 0.825 | 0.715 | 0.762 | 9/11 | 1343 (1552) | 1733 | **no** |
| multi k=6 + anclas | 0.943 | 0.754 | 0.667 | 0.696 | 9/11 | 932 (1076) | 1256 | sí |
| **multi k=8 + anclas** | **0.961** | **0.796** | **0.700** | **0.762** | **10/11** | **1138 (1334)** | **1494** | **sí** |
| hybrid k=8 + anclas | 0.929 | 0.771 | 0.716 | 0.617 | 11/11 | 1150 (1395) | 1562 | **no** |

## Recomendación: `multi`, k = 8, historial «seguimiento», anclas activadas (`retrieval.RECOMENDADA`)

- **Combinados:** el modo multi duplica el recall de los combinados frente a dense con el mismo k (0.375 → 0.696 con k=6;
  0.463 → 0.762 con k=8). Era el punto débil conocido desde el v2.
- **k = 8 frente a 6:** +0.035 en sección (760 frases), +0.033 en recall de validation, +0.066 en combinados y un caso de
  control más, a cambio de ~205 tokens más de prompt (~+22 %). Se nota en el tiempo de prefill (primer token), pero no en el de
  generación, que domina la latencia.
- **k = 10 queda descartado:** prompt + referencia llega a 1 733 tokens, por encima de `max_length` 1536. Además, la ganancia
  sobre k=8 es pequeña (+0.03 en sección y 0 en combinados).
- **Anclas:** no cambian las 760 frases (±0.002), suben el recall de validation en los casos de dato sensible y fuera de
  cobertura (+0.013 global) y resuelven CTRL-03 (préstamo → G05-v2-003) y CTRL-04 (PIN → G04-v1-002).
- **hybrid** mejora los casos de control (coincidencia léxica), pero baja el acierto de guía en las 760 frases (0.929 frente a
  0.961) y con k=8 supera `max_length`. Se descarta.

**Riesgos y límites:**
- Con k=8 el prompt medio (1 138 tokens) es mayor que lo visto en entrenamiento: los ejemplos tenían de 0 a 6 fragmentos (216 de 545 con 6; ninguno con más) y
  826 tokens de media, contando la respuesta. El v3 final se entrena con los mismos contextos, así que es un cambio de
  distribución en la inferencia que hay que vigilar en validation antes del test (derivación innecesaria, «no cubre» con el gold delante).
- **CTRL-01** («el cajero no me devolvió la tarjeta») sigue sin recuperar G01-v2-001: trae G01-v2-002 pero no el paso de
  bloquear. Es un problema de vocabulario de la guía para E5 («no me devolvió»), no de k. Se propone para la revisión de guías (10B).
- Validation tiene solo 8 combinados y el control 12 casos: las diferencias de un caso no son significativas.

**Cambio registrado:** `app.py`, `evaluate.py` y `run_control.py` toman sus valores predeterminados de `retrieval.RECOMENDADA`.
`evaluate.py` guarda `k`, `modo_buscador` y `buscador` (`history_policy`, `anclas`) en `metrics.json`. La evaluación final usará
esta configuración. Antes: demo dense k=4 con historial «siempre»; evaluaciones v3b dense k=6.
