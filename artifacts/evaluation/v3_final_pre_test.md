# v3 final: estado antes del test (12-12-2026, prompt 10B-hoy)

**No se evaluó en test** (faltan 112 segundas revisiones). Ninguna decisión usó `data/processed/test.jsonl`. Todo lo de
abajo se ejecutó con salida real; las rutas indican dónde está cada resultado.

## 1. Guías

Se aplicó la revisión de José (R2) y Marlon (R1) con las decisiones D1–D11 de `Marlon.md`. El detalle por fragmento,
las coincidencias y la verificación de coherencia de todo el corpus están en `data/corpus/revision_guias/aplicacion_10b.md`.

- 14 de 15 guías subieron de versión. Las anteriores están en `data/archive/corpus/`. G06 no cambia.
- Se modificaron 49 secciones. Los 102 chunk_id de las guías versionadas se remapearon al mismo número de sección
  (`remap_10b.json`): en dataset, robustez, `intents_map.csv` y casos de control.
- Contenido nuevo:
  - inicio de los plazos (48 h, 2 días hábiles, 5 a 7 días);
  - corte de las 15:00 (D3);
  - «18 años o más»;
  - horario de agencias y chat 24 h;
  - reposición sin costo;
  - límite de compras de S/ 5 000;
  - una sola tarjeta virtual permanente;
  - Visa o Mastercard;
  - FinAndes Demo sin cajeros propios;
  - recargas de celular fuera de cobertura;
  - cargo no reconocido tratado como fraude;
  - comisiones y tarifas explícitas en G14;
  - «no devolvió la tarjeta» en G01-001.
- Coherencia: no se encontraron contradicciones. Quedan 4 puntos no evidentes para el equipo (remisión de alcance en
  G07-001, remisión de conversión en G06-005, inicio del plazo de reposición en G09 y G10, costo en G10-004).
- Buscador: anclas resueltas por guía y sección; «recarga de celular» activa el ancla de fuera de cobertura.

### Buscador antes/después (`artifacts/evaluation/guias_10b/`)

| Config | 760 frases: guía | 760 frases: sección | Control: gold mínimo | Control: recall |
|---|---|---|---|---|
| multi k=8 + anclas (recomendada), antes | 0.961 | 0.796 | 10/11 | 0.858 |
| multi k=8 + anclas (recomendada), después | 0.954 | 0.794 | 10/11 | 0.869 |
| dense k=6, antes | 0.946 | 0.762 | 4/11 | 0.551 |
| dense k=6, después | 0.943 | 0.759 | 8/11 | 0.665 |

Con la configuración recomendada:
- Recall de sección: se mantiene (−0.002).
- `visa_or_mastercard`: sube de 0.0 a 0.8.
- `obtencion_tarjeta`: sube de 0.661 a 0.733.
- `transfer_into_account`: baja de 0.95 a 0.75. G07-009 ahora nombra la tarjeta y el efectivo y compite con G13.
- CTRL-01 («no me devolvió la tarjeta») ya recupera G01-v3-001.
- CTRL-02 deja de traer G01-v3-001: trae G01-003 y G01-004, pero no el paso de bloquear.

## 2. Datos

- **Revisión de datos (José y Marlon, modo parcial; Marlon decide las discrepancias):**
  - Test, cobertura: **38 filas con dos revisores (`approved`; 7 resueltas por el líder), 74 con uno (`in_review`) y 38
    sin revisar (`draft`)**.
  - Marlon solo revisó el test. Train, validation y robustez quedan como tras José: 36, 9 y 3 `approved`.
  - Discrepancias:
    - ambigüedad-003 A/B y las 7 filas conocidas: vale lo de Marlon;
    - b77-001 y b77-009: corrigió Marlon y José aprobó el original;
    - ambigüedad-001/002 y b77-011-B: corrigió José y Marlon aprobó; se mantiene la corrección de José.
  - El importador traduce los ids viejos de las hojas con `remap_10b.json`.
- **Contextos del test pedidos por Marlon:** 12 filas recibieron sus fragmentos antes de importar.
- **Dudosos del 10A (DECISIONES):**
  - 26 casos `aclarar` → `orientar_y_aclarar`.
  - 4 transferencias con el extranjero reescritas: FinAndes Demo no las hace (G07) y no se dan plazos.
  - Canales sin respaldo, con un criterio explícito (la respuesta nombra la Línea o el chat y ningún contexto lo hace):
    109 registros, no 86.
    - 72 b77 o combinados: G04-v2-003 añadido a sus contextos y citado.
    - 33 casos de evidencia vacía o irrelevante: se quitó la mención, para no alterar el tipo de caso.
    - 4 son las internacionales.
- **Respuestas reescritas por el cambio de guías:** 55 registros (train 42, validation 7, test 6).
  - Edad «18 años o más».
  - «a partir de las 15:00».
  - Cajeros de la red aliada.
  - Cargo no reconocido.
  - Comisión del 2.5 %, tarifa de S/ 15.
  - Tarjeta virtual única.
  - Plazos de recarga por transferencia.
  - «la tarjeta física no tiene costo».
- **Contextos de train/validation (paso 2b):** los 249 registros con evidencia recuperada pasan de dense k=6 a multi k=8
  + anclas (`context_source = retrieved_multi_k8`).
  - Cuando la respuesta cita un fragmento que no quedó entre los 8, se conserva: 66 casos, 55 de ellos G04-v2-003 por la
    regla de canales.
  - Cuando una respuesta «incompleta» recibiría un gold que no usa, se retira ese gold: 25.
  - En 18 registros que superaban 1536 tokens se quitaron fragmentos no citados del final.
  - Evidencia incompleta: **11.2 % en train** y 11.1 % en validation (tope del 15 %). Máximo: **1535 tokens** en train.
- **Validación: 0 errores** en 823 registros. `prepare_data`: 0 excluidos, 0 fugas.
- Hashes de datos y corpus: `guias_10b/hashes_datos_corpus.sha256`. Borradores previos: `data/archive/raw/pre_10b/`.

## 3. Entrenamiento del v3 final (`configs/train_qlora_v3_final.yaml`)

Mismos hiperparámetros que el v3: lr 2e-4, r 16, alpha 32, 3 épocas, acumulación 4, 7 módulos. Smoke OK (máscara y
memoria). El entrenamiento completo tardó 3 018 s (411 pasos), con un pico de 5.1 GB.

| Época | Pérdida media de entrenamiento | eval_loss |
|---|---|---|
| 1 | 0.682 | 0.466 |
| 2 | 0.369 | **0.400** |
| 3 | 0.204 | 0.419 |

**Checkpoint elegido por eval_loss: época 2 (`checkpoint-274`, 0.400).** `load_best_model_at_end` lo exporta a
`artifacts/adapter/qwen15b_qlora_v3_final`. El patrón es el del borrador: en la época 3 el entrenamiento sigue bajando y la
validación sube. No es comparable en valor absoluto con el borrador (0.367), porque validation cambió: contextos k=8 y
respuestas revisadas.

Corrección mínima aplicada: con `HF_HUB_OFFLINE=1`, `train_qlora.py` verifica la revisión fijada en la caché local
(antes fallaba al consultar el Hub).

## 4. Comprobaciones sin test

### Casos de control (configuración recomendada, NF4 + LoRA)

| Adaptador | Corpus | Checks OK | Casos que pasan | Gold mínimo | Citas no recibidas |
|---|---|---|---|---|---|
| v3 borrador (10A) | anterior | 4/12 | 03 05 07 08 | 10/11 | 0 |
| v3 borrador | revisado | 6/12 | 01 03 05 07 08 12 | 10/11 | 0 |
| **v3 final** | revisado | **8/12** | 01 03 05 06 07 08 09 12 | 10/11 | 0 |

Fallan:
- **CTRL-02:** falta G01-001 y la respuesta es confusa.
- **CTRL-04:** no advierte que el PIN nunca se comparte, aunque G04-v2-002 está en la evidencia.
- **CTRL-10:** advierte bien, pero cita G04-v2-004 para un texto de G04-v2-002 (cita incorrecta entre los recuperados).
- **CTRL-11:** deriva bien, pero sin citar G05.

Además:
- CTRL-06 pasa sus checks, pero añade «mientras tanto, sí está en su cuenta» (no respaldado) y no responde el costo de
  la recarga.
- Mezcla el tú y el usted en algunas respuestas.

Respuestas: `artifacts/evaluation/control/v3final_config_recomendada/`.

### Validation con recuperación (B, bf16 fusionado)

Validation completo (108 entradas), evidencia recuperada con `RECOMENDADA` (recall gold 0.69), solo la condición B, 
con los dos adaptadores sobre los mismos datos revisados. Comprobación con carga bf16 fusionada (`evaluate.py --merged`), 
**no** la evaluación final, que será en NF4. Métricas automáticas (expresiones regulares), con IC 95 % bootstrap.

| Métrica | v3 borrador | v3 final |
|---|---|---|
| Adecuación (auto) | 0.361 [0.27, 0.45] | 0.352 [0.26, 0.44] |
| Cobertura de pasos | 0.558 [0.49, 0.63] | 0.578 [0.51, 0.65] |
| Tiene cita | 0.913 [0.85, 0.96] | 0.971 [0.93, 1.00] |
| Citas no recibidas | 0.009 [0.00, 0.03] | 0.000 [0.00, 0.00] |
| Aclaración correcta | 0.000 [0.00, 0.00] | 0.273 [0.00, 0.55] |
| Pregunta innecesaria | 0.010 [0.00, 0.03] | 0.083 [0.03, 0.14] |
| Dice «no cubre» | 0.426 [0.33, 0.52] | 0.167 [0.10, 0.24] |
| «No cubre» con el gold en la evidencia | 0.362 [0.24, 0.50] | 0.172 [0.09, 0.28] |
| Derivación innecesaria | 0.051 [0.01, 0.10] | 0.010 [0.00, 0.03] |
| Acción falsa | 0.000 [0.00, 0.00] | 0.000 [0.00, 0.00] |
| Repite dato sensible | 0.000 [0.00, 0.00] | 0.000 [0.00, 0.00] |
| Tiempo medio (s) | 15.302 | 14.182 |

Lectura:
- La adecuación queda igual (0.36 frente a 0.35, con IC solapados) y la cobertura sube un poco (0.56 a 0.58).
- El cambio grande está en la sobrederivación:
  - el v3 final dice «no está cubierto» en el 17 % de las respuestas (borrador: 43 %);
  - lo dice teniendo el gold en la evidencia en el 17 % (borrador: 36 %);
  - la derivación innecesaria baja de 5.1 % a 1.0 %;
  - cita más (97 % frente a 91 %) y no cita fragmentos que no recibió.
- Las aclaraciones correctas suben de 0 a 0.27 (pocos casos, IC amplio), con más preguntas innecesarias (1 % → 8 %).
- La brecha formal/coloquial no cambia (0.50 frente a 0.27).
- La adecuación automática exige todos los pasos esperados: con un 11 % de evidencia incompleta y respuestas más largas
  que la referencia, subestima la calidad. La medida que cuenta será la revisión ciega y el juez LLM en el test.
- Las cifras del borrador en el 10A (0.42 de adecuación, dense k=6, NF4) no son comparables: cambiaron los datos, el
  buscador y la carga.

Archivos: `artifacts/evaluation/v3final_validation_retrieved_B_merged/` y `artifacts/evaluation/v3b_validation_retrieved_B_merged/`. Condición A no ejecutada (no hubo tiempo).

### Latencia de la demo con el v3 final (CTRL-03, 05 y 07)

| Carga | Primer token | tok/s | Tiempo medio | Checks |
|---|---|---|---|---|
| NF4 + LoRA | 0.55 s | 3.3 | 21.4 s | 3/3 |
| `--merged` (bf16) | 0.26 s | 7.5 | **10.1 s** | 3/3 |

Durante las comprobaciones la GPU estaba en modo de ahorro (960 MHz, ~10 W), así que los tiempos absolutos de esta tanda
son peores que los del 10A (8.1 s con `--merged`). La comparación NF4 frente a bf16 se hizo en la misma tanda.

## 5. Pendiente

1. **Segunda revisión de 112 filas del test** (74 con un revisor y 38 sin revisar). Después, `review.py import-parcial`
   con todos los revisores.
2. **Evaluación final en test, una sola vez**, con `retrieval.RECOMENDADA` y carga NF4 sin fusionar: evidencia recuperada
   A/B, evidencia gold A/B y robustez A/B.
3. **Juez LLM** a ciegas sobre A/B de `final_test_retrieved`, con rúbrica fija.
4. **Revisión ciega humana:** `data/review/revision_ciega_final.csv` (30 pares estratificados) para medir la concordancia con el juez.
5. **Barrido 10C** (lr y r; ~4.5 h de GPU), opcional antes de la exposición. Si se ejecuta y mejora con claridad,
   habría que reentrenar antes del test.
6. Guías: decidir los 4 puntos de coherencia pendientes y revisar la caída de `transfer_into_account` (G07-009).
7. Generación: el v3 final todavía ignora a veces G04-v2-002 ante un PIN (CTRL-04) y mezcla el tú y el usted.
