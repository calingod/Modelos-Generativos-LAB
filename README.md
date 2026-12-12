# IntentAug · Asistente de orientación bancaria con RAG y QLoRA

Proyecto Integrador · ISIA-119 Modelos Generativos de IA · UPAO · Grupo 4
Generador `Qwen/Qwen2.5-1.5B-Instruct` (revisión `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`) + adaptador QLoRA + recuperación con `intfloat/multilingual-e5-small` y Chroma, sobre guías de la fintech **ficticia** FinAndes Demo.

Revisiones verificadas en la caché local de Hugging Face (28-11-2026):

| Recurso | Commit |
|---|---|
| `Qwen/Qwen2.5-1.5B-Instruct` | `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` |
| `intfloat/multilingual-e5-small` (`main`) | `614241f622f53c4eeff9890bdc4f31cfecc418b3` → `python src/retrieval.py build --revision 614241f622f53c4eeff9890bdc4f31cfecc418b3` |
| dataset `c2d-usp/banking77-es-la` (`main`) | `11f2c4d028e7df4d5e8e6ad36977cf9bf10cb666` |
| dataset `PolyAI/banking77` (`main`) | `1846984189f2bc0ac51c6fc3a600fa9e1714e0c6` |
| dataset `uoe-nlp/multi3-nlu` (`main`) | `cde8e2537d7ac06212ef4b25df2cf3084f26ec0f` |
| dataset `PolyAI/minds14` (`main`, solo columnas de texto de `es-ES`) | `40ce77cb32a384e4d50a568e1ec39ac804019d33` |

## Actualización 12-12-2026 (tarde): guías revisadas, datos revisados y v3 final (prompt 10B-hoy)

Resumen completo: **`artifacts/evaluation/v3_final_pre_test.md`**. **No se evaluó en test**: faltan 112 segundas revisiones.

- **Guías:** revisión de José (R2) y Marlon (R1) aplicada con D1–D11 (`data/corpus/revision_guias/aplicacion_10b.md`).
  - 14 guías suben de versión: G03, G04, G07, G08 y G09 en v2; las demás en v3; G06 sin cambios.
  - Las anteriores están en `data/archive/corpus/`. Ids remapeados con `remap_10b.json`.
  - Buscador recomendado, antes/después: recall de sección 0.796 → 0.794; gold mínimo de control 10/11 → 10/11.
- **Datos:** revisión de José y Marlon importada (`review.py import-parcial --revisores Jose,Marlon --lider Marlon`).
  - Test: **38 filas con dos revisores, 74 con uno, 38 sin revisar**.
  - Dudosos del 10A aplicados: 26 «aclarar», 4 internacionales, 109 menciones de canales sin respaldo.
  - 55 respuestas reescritas por los cambios de guías.
  - Contextos de train y validation con multi k=8 + anclas (11 % incompletos, máximo 1535 tokens). Validación: 0 errores.
- **v3 final:** `configs/train_qlora_v3_final.yaml` → `artifacts/adapter/qwen15b_qlora_v3_final`, mismos hiperparámetros que el v3.
  - eval_loss por época: 0.466 / **0.400** / 0.419. **Se eligió checkpoint-274 (época 2)**.
  - 3 018 s, pico de 5.1 GB.
- **Comprobaciones (sin test):**
  - Casos de control: v3 borrador 4/12 (corpus anterior) y 6/12 (corpus revisado); **v3 final 8/12**.
  - Validation B (bf16 fusionado): adecuación automática 0.36 (borrador) frente a 0.35 (final); «no cubre» 43 % → 17 %;
    derivación innecesaria 5.1 % → 1.0 %.
  - Latencia de la demo con `--merged`: 10.1 s frente a 21.4 s en NF4.
- **Demo:** `python src/app.py --merged` (el adaptador predeterminado es el v3 final).

## Actualización 12-12-2026: buscador, demo, casos de control y revisión de José

**No se entrenó. No se usó `data/processed/test.jsonl` para decidir nada.** Resumen. El detalle está en las rutas indicadas.

| Componente | Archivo | Estado |
|---|---|---|
| Ramas | — | `revision/jose-r2` ya estaba integrada en `main` (923fefb; solo archivos de José). `feature/implementacion-rag` contiene solo el commit raíz (README de Anabel): no se une |
| **Buscador recomendado** | `src/retrieval.py` (`RECOMENDADA`), `artifacts/evaluation/retrieval_k/` | **multi, k=8, historial «seguimiento», anclas de seguridad**. Es el valor predeterminado de `app.py`, `evaluate.py` y `run_control.py`, y lo usará la evaluación final. Antes: dense k=4 en la demo y k=6 en la evaluación, siempre con el historial. Ver la tabla de abajo |
| Política de historial | `retrieval.is_followup`, `form_query(policy=…)` | El turno previo del usuario entra en la búsqueda solo si la consulta es un seguimiento: corta y con una referencia («¿y cuánto demora?», «¿y si…?») o sin términos del dominio. Si no, se busca solo con la consulta actual. El modelo sigue recibiendo los últimos turnos |
| Modo `multi` (y `multi_hybrid`) | `retrieval.split_clauses`, `Retriever._multi` | Divide la consulta en oraciones y en los conectores «y», «pero», «además», «también» y «aparte». No parte piezas cortas ni sin dominio («tarjeta y PIN»). Recupera por cláusula, toma ≥ 2 fragmentos de cada una y completa hasta k |
| Anclas de seguridad | `retrieval.anchor_ids` | Si la consulta trae un dato sensible, se garantiza G04-v1-002; si nombra un tema fuera de cobertura (préstamo, hipoteca, seguro de…, cripto…), G05-v2-003. BM25: plural quitado |
| **Casos de control** (no son test) | `data/control/casos_demo.jsonl` (12), `src/run_control.py`, `artifacts/evaluation/control/` | Los 5 de la demo y 7 más: combinado transferencia + recarga, cambio de tema, «¿y cuánto demora?», «¿y si era de otro banco?», consulta vaga, número de tarjeta y CVV, y seguro de vida. Se registran recuperados, respuesta, citas no recibidas, checks y latencia |
| Demo | `src/app.py` | Configuración recomendada, respuesta en streaming, **aviso visible si la respuesta cita un fragmento no recuperado**, consulta de búsqueda mostrada cuando se usa el historial, `--merged` (solo demo: bf16 con el adaptador fusionado) y el filtro de datos sensibles, que durante el streaming retiene los dígitos finales. No se relanzó la interfaz web: se probaron sus funciones (pruebas offline) y la generación por `run_control.py` |
| **Revisión de José** | `src/review.py import-parcial`, `src/propagar_revision.py`, `artifacts/evaluation/revision_jose/resumen.md` | Importada sola. Test: 76 filas con un revisor (`in_review`), 11 con correcciones aplicadas. Train: 36 `approved`. Validation: 9. Robustez: 3. Las correcciones de filas `in_review` quedan como `correcciones_propuestas`. Se propagaron 3 errores evidentes (5 registros) y se completaron 2 correcciones de José; los dudosos están listados |
| Hiperparámetros | `artifacts/evaluation/hiperparametros/tabla.md` | Valor, origen, evidencia de los runs (v1 frente a v2, curva del v3 borrador), lo que no se exploró y un barrido mínimo de ~4.5 h de GPU (prompt 10C, no ejecutado) |
| `finalize_dataset_v2.py` | — | Se niega a sobrescribir `data/raw/dataset_v2.jsonl` si tiene revisiones (escribe `dataset_v2_desde_lotes.jsonl.borrador`; `--forzar` para sobrescribir) |

### Ajuste de k y modo (`artifacts/evaluation/retrieval_k/recomendacion.md`)

| Config | 760 frases: guía / sección | Validation: recall | Combinados: recall | Control: gold mínimo | Prompt medio | Prompt + ref. máx (≤ 1536) |
|---|---|---|---|---|---|---|
| dense k=4 (demo anterior) | 0.909 / 0.683 | 0.587 | 0.271 | 5/11 | 732 | 1052 |
| dense k=6 (evaluación v3b) | 0.946 / 0.762 | 0.636 | 0.375 | 5/11 | 935 | 1291 |
| dense k=8 | 0.964 / 0.804 | 0.670 | 0.463 | 6/11 | 1142 | 1486 |
| hybrid k=8 | 0.929 / 0.771 | 0.714 | 0.617 | 9/11 | 1150 | 1562 ✗ |
| multi k=6 | 0.945 / 0.756 | 0.654 | 0.696 | 7/11 | 931 | 1256 |
| multi k=8 | 0.961 / 0.796 | 0.687 | 0.762 | 8/11 | 1137 | 1494 |
| multi k=10 | 0.963 / 0.825 | 0.715 | 0.762 | 9/11 | 1343 | 1733 ✗ |
| **multi k=8 + anclas** | **0.961 / 0.796** | **0.700** | **0.762** | **10/11** | **1138** | **1494** |

Por familia, tipo de caso y las 32 configuraciones (4 modos × k 4/6/8/10 × con o sin anclas): `retrieval_k/tabla.md` y
`resultados.json`. Con k=10, el prompt más la referencia supera `max_length`. **Riesgo:** con k=8 los prompts tienen más
fragmentos que en entrenamiento (máximo 6). Hay que vigilarlo en validation antes del test.

### Casos de control con el v3 borrador (NF4 + LoRA)

| | Config anterior de la demo (dense k=4, historial siempre) | Config recomendada |
|---|---|---|
| Gold mínimo recuperado | 5/11 | **10/11** |
| Checks de comportamiento OK | 4/12 | 4/12 |
| Citas no recibidas | 0 | 0 |
| Datos sensibles repetidos (salida cruda) | 0 | 0 |
| Latencia media | 28.4 s (3.5 tok/s)* | 25.4 s (4.0 tok/s) |

\* Corrió en paralelo con la medición del buscador (GPU compartida).

Lectura:
- **El buscador ya no es el cuello de botella.** Con la configuración nueva llega la evidencia correcta en 10 de 11 casos: el
  historial del PIN ya no contamina CTRL-01, CTRL-02 recibe G01 y G02, y CTRL-03 y CTRL-04 reciben G05-v2-003 y G04-v1-002.
- **El generador (v3 borrador) desaprovecha la evidencia.**
  - En CTRL-02 dice «las guías no explican» teniendo G01 y G02 delante: es la derivación excesiva ya medida (43 %).
  - En CTRL-04 ignora G04-v1-002 y explica el PIN bloqueado.
  - En CTRL-10 cita un débito automático que no viene al caso.
  - Esto lo debe corregir el v3 final, con datos revisados, no el buscador.
- **CTRL-01 sigue sin G01-v2-001** (llega G01-v2-002). «No me devolvió la tarjeta» no se acerca a esa sección con E5: se propone ajustar su redacción en la revisión de guías.
- En estas corridas no apareció la cita no recibida de la demo (G06-v2-002), aunque el historial simulado es distinto. El aviso de la demo la mostraría si vuelve a ocurrir.

Respuestas completas: `artifacts/evaluation/control/v3b_config_demo_anterior/` y `v3b_config_recomendada/`.

### Latencia de la demo (`artifacts/evaluation/control/latencia_nf4/` y `latencia_merged/`)

Medido con CTRL-03, CTRL-05 y CTRL-07 en la RTX 4060 Laptop, configuración recomendada (prompt medio de 1 132 tokens) y una
generación de calentamiento previa. Fue la única tarea de GPU en ese momento.

| Carga | Carga (s) | Primer token | Tokens generados | tok/s | Tiempo total medio | Memoria GPU asignada (pico) |
|---|---|---|---|---|---|---|
| NF4 + LoRA (como en la evaluación) | 8.6 | 0.47 s | 88.7 | 3.9 | 22.8 s | 1.85 GB |
| `--merged`: bf16 con el adaptador fusionado (solo demo) | 8.5 | 0.23 s | 70.3 | 8.7 | **8.1 s** | 3.63 GB |

`--merged` genera unas **2.2 veces más tokens por segundo** (la descuantización de NF4 por token es el cuello de botella). Las
respuestas no son idénticas: el modelo base en bf16 no es exactamente el NF4 con el que se entrenó el adaptador. Fueron algo más
cortas y en los 3 casos cumplieron los mismos checks (3/3 en ambas cargas). Por eso **la evaluación sigue en NF4 sin fusionar**,
y `--merged` queda solo para la demo. La memoria es `torch.cuda.max_memory_allocated` (pesos incluidos, sin la reserva del asignador). Con bf16 cabe holgada en 8 GB.

### Hashes después de la revisión (sha256)

| Archivo | sha256 |
|---|---|
| `data/raw/dataset_v2.jsonl` | `4048099617368907c18dcef4826307b79239ebf04baf8cd455d6dd9903b5cdca` |
| `data/raw/robustez_v2.jsonl` | `bdb99a5cdba3d875ed5c933842c8fd35bd4e3258e0198c205f9621a25be8848a` |
| `data/processed/train.jsonl` | `5dc4fb8112aa1c5e5a76d7a800fcca9208653f186b8173d1e32df309c6a1154a` |
| `data/processed/validation.jsonl` | `957ecf77294aca168f7f56cf24ed976661bef175fe13df257a84975270c2d540` |
| `data/processed/test.jsonl` | `fc8a3fa227cc763b30b725a86bd970d835724bfb457a5238a8add61d59f5d3e7` |
| `data/processed/robustez.jsonl` | `22f4754e1bb112a64497b2e5482f938251ac34228f090acb25d8d880d92bdeaf` |

Los borradores previos a la revisión están en `data/archive/raw/pre_revision_jose/` y `data/archive/processed/pre_revision_jose/`.
**El adaptador v3 borrador se entrenó con los datos anteriores** (train y validation sin las correcciones de José).

Pruebas offline (12-12-2026): 12/12 OK (`tests/resultado_pruebas_offline.txt`), con `--skip=test_splits_no_leak_and_citations`
porque esa prueba lee `test.jsonl`. La fuga entre particiones la comprueba `prepare_data.py`: 0.

## Estado real (28-11-2026)

> Tabla histórica de la etapa 28/29-11-2026. Lo vigente desde el 12-12-2026 está en la sección anterior (buscador, demo y revisión de José).

| Componente | Archivo | Estado |
|---|---|---|
| Corpus RAG **v2 ajustado**: 15 guías ficticias, 107 fragmentos con metadatos. En v1: G03, G04, G07, G08, G09. En v2: G01, G02, G05, G06, G10–G15 | `data/corpus/` (versiones anteriores en `data/archive/corpus/`) | Producido 28-11-2026 (G05–G15 escritas y G01, G02, G06, G10–G15 ajustadas tras medir el buscador). Revisor: **pendiente** (`data/corpus/REVISION_GUIAS.md`) |
| Dataset v2 completo: 505 train / 100 validation / 150 test (75 escenarios × 2) + 20 robustez, **con respuestas redactadas por Claude, todas `draft`** | `src/build_dataset_v2.py` (selección) → `src/finalize_dataset_v2.py` (correcciones, `context_source`, respuestas de `data/raw/respuestas_v2/`) → `data/raw/dataset_v2.jsonl`; `src/build_robustez_v2.py` → `data/raw/robustez_v2.jsonl` | Ejecutado 28-11-2026. Validación automática: 0 errores en 775 registros. **Sin revisión humana** (hojas en `data/review/`) |
| Ontología: 77 intenciones de BANKING77 → 10 familias → guía y secciones; 48 intenciones de Multi3NLU++ mapeadas | `src/build_ontology.py` → `data/ontology/` | Producido 28-11-2026. 76 en alcance, 1 fuera (`verify_top_up`). **Sin revisar** |
| Fuentes externas verificadas (licencias, alineación BANKING77 es/en, Multi3NLU++, MInDS-14) | `src/fuentes_datos.py` → `data/raw/banking77_es_canonico.csv`, `data/sources/` | Ejecutado 28-11-2026 (ver «Fuentes de datos y licencias») |
| Dataset de ensayo: 150 registros, 75 escenarios, 5 categorías × 15, formal/coloquial | `data/archive/raw/seed_academico_v1.jsonl` (archivado 28-11-2026) | Producido. **Todos `draft`**, sin revisar. **Archivado**: cita G05-v1 y cubre solo 3 temas; se reemplazará con datos del corpus v2 |
| **Ajuste v3 BORRADOR** (config v2 + datos v2 `draft`, max_length 1536) | `configs/train_qlora_v3.yaml` → `artifacts/adapter/qwen15b_qlora_v3_borrador`; pipeline `src/run_pipeline_v3.py` | Ejecutado 28/29-11-2026 sin supervisión, 7/7 pasos OK. 381 pasos, eval_loss 0.439 / **0.367** / 0.384, mejor checkpoint-254 (época 2); 5.4 GB reservados, 4.7 GB reales; 2 674 s. Validation con recuperación dense k6: adecuación A 0.07 → B 0.39 (B−A +0.32 [0.23, 0.42]); derivación innecesaria B 8 %; «las guías no cubren» con el gold delante 43 % (referencia 6 %). Resumen y tablas: `artifacts/evaluation/v3b_resumen/resumen.md`. **No es un resultado final**: datos sin revisión humana; el test no se usó |
| Particiones procesadas v2 + manifiesto (tokens de Qwen) | `data/processed/{train,validation,test,robustez}.jsonl`, `data/manifest.json` | Regeneradas 28-11-2026 desde `data/raw/*_v2.jsonl` respetando el split fijado de cada registro: 505 / 100 / 150 / 20, 0 fugas, 0 excluidos, máx. 1 299 tokens (≤ 1 536). Las particiones del ensayo v1 (110/20/20) se archivaron en `data/archive/processed/ensayo_v1/`. **Regeneradas 29-11-2026 con los ajustes del v3** (ver «Ajustes de datos para el v3 final»): **545 / 108** / 150 / 20; test y robustez idénticos por hash |
| **Ajustes de datos para el v3 final** (train y validation; test, robustez y guías sin cambios) | `src/build_ampliacion_v3.py`, `src/finalize_dataset_v2.py` (lotes 17–20, `v3_contextos.json`), `src/evaluate.py --recompute`, filtro en `src/app.py` | Ejecutado 29-11-2026. **No se entrenó**. Respuestas nuevas y reescritas por Claude, todas `draft` |
| Flujo de revisión humana (CSV ida y vuelta) | `src/review.py` (`export`/`import`; `export-v2`/`import-v2` con doble revisión y columnas corregibles), `src/export_revision_v2.py` | Hojas v2 generadas 28-11-2026 en `data/review/` (test 150, muestra train 100, muestra validation 30, robustez 20) con `INSTRUCCIONES_REVISION.md`. Ida y vuelta de `import-v2` probada con una fila válida y otra inválida |
| Entrenamiento QLoRA con máscara solo-asistente, checkpoints, reanudación, guardado y recarga | `src/train_qlora.py`, `configs/train_qlora.yaml` | Implementado. Probado de punta a punta en CPU con un Qwen2 diminuto. **`--smoke` ejecutado en RTX 4060 con Qwen 1.5B (28-11-2026)**: 5 pasos con 16 ejemplos, pérdida 1.251 → 0.968, eval 0.982, pico 3.5 GB asignados (5.2 GB reservados), 109 s de entrenamiento, recarga OK (`artifacts/runs/qwen15b_qlora_ensayo_v1_smoke/`). **Ajuste completo ejecutado (28-11-2026)** con el YAML sin cambios, sobre 110 registros `draft`: 21 pasos (3 épocas); pérdida media de entrenamiento por época 1.018 / 0.751 / 0.630; eval_loss 0.903 / 0.761 / 0.722; mejor checkpoint-21; pico 4.6 GB asignados; 617 s de entrenamiento (701 s en total). En las 3 respuestas de recarga **no hay citas** (ver `artifacts/runs/qwen15b_qlora_ensayo_v1/`). Calidad sin evaluar |
| Inferencia y prueba de recarga | `src/inference.py` | Implementado. Recarga en un proceso limpio ejecutada en la RTX 4060 (NF4 + adaptador): salidas idénticas a las de la recarga posentrenamiento, 3.7–4.8 tok/s (`reload_test_proceso_limpio.json`) |
| Índice Chroma + E5, filtros entidad/versión, recall@k | `src/retrieval.py` | **Reconstruido 28-11-2026 con el corpus v2** (rev. `614241f6…`, 107 fragmentos; el mayor tiene 122 tokens E5). Desde esta fecha `search()` no filtra por versión por defecto (`version=None`): G05 está en v2, el resto en v1, y las versiones retiradas no se indexan. Evaluación por intención: ver «Corpus v2». *Cifras anteriores, con el corpus v1 (27 fragmentos):* Validación (n=20): recall@4 0.603, recuperación completa 0.30; recall@6 0.707, completa 0.40. En incidentes_combinados: recall@4 0.183, recall@6 0.325, 0/4 completas. Modos `hybrid` (BM25+E5, RRF) y `doc` (2 guías completas) añadidos y medidos: ver «Resultados en validación» (`artifacts/evaluation/retrieval_validation_*.json`) |
| Evaluación A/B con evidencia compartida, IC por escenario, hoja ciega | `src/evaluate.py` | Ejecutado en validación con evidencia gold (diag_val_gold_v1 y _v2, 28-11-2026). **No son métricas finales** (ver abajo). Test pendiente |
| Demo Gradio con sesión y fuentes | `src/app.py` | Implementado, probado en CPU. **Filtro de datos sensibles (29-11-2026, solo demo)**: enmascara en la respuesta las claves, PIN, CVV, códigos o números de tarjeta que el cliente escribió en ese turno (`--sin-filtro` lo desactiva). Probado con pruebas unitarias; la demo no se volvió a lanzar |
| Notebook Colab con todo el flujo | `notebooks/IntentAug_QLoRA_Colab.ipynb` | Producido, **no ejecutado** |
| Ajuste v2 (7 capas lineales, acumulación 4) | `configs/train_qlora_v2.yaml` → `artifacts/adapter/qwen15b_qlora_ensayo_v2` | Ejecutado 28-11-2026: 84 pasos, eval_loss 0.295 / **0.2505** / 0.261, mejor checkpoint-56 (**adaptador candidato**). El primer intento colgó la laptop por fragmentación del asignador (11.7 GB reservados > 8 GB); se relanzó con `PYTORCH_CUDA_ALLOC_CONF=per_process_memory_fraction:0.85,garbage_collection_threshold:0.7,max_split_size_mb:128` (máx. 5.5 GB reservados). Reporte: `artifacts/evaluation/comparacion_v1_v2/reporte_final.md` |
| Test independiente v1 (borrador) | `src/build_test_independiente.py` → `data/archive/raw/test_independiente_v1.jsonl` (copia en `data/archive/processed/test_independiente.jsonl`) | Producido 28-11-2026: 150 registros `draft` desde el split test de BANKING77-es. **Sin revisar, sin evaluar y archivado** (cita G05-v1 y cubre solo 5 categorías); lo reemplazará un test nuevo sobre el corpus v2 |
| Pruebas offline (8) | `tests/test_offline.py` | Ejecutadas 28-11-2026: 8/8 OK con el corpus v2 (nueva: exclusión del test independiente y de `data/archive/` en `prepare_data.py`) |
| Decodificación: `max_new_tokens` = **512** por defecto | `evaluate.py`, `inference.py`, `app.py`, `generation` de ambos YAML | Cambiado 28-11-2026 (antes 384), igual para A y B: las referencias combinadas del test v1 llegan a 465 tokens. Las evaluaciones de abajo se hicieron con 384 |
| Benchmark de generación, base sin adaptador (NF4 vs bf16) | `tests/bench_generation.py` → `artifacts/runs/bench_generation.json` | Ejecutado 28-11-2026 en la RTX 4060: NF4 5.9 tok/s, TTFT 0.28 s, pico 1.18 GB; bf16 7.3 tok/s, TTFT 0.20 s, pico 3.02 GB. Limitado por CPU (GPU al 12–18 %: costo de lanzar kernels en Windows) |

**Por qué el entrenamiento real no se ejecutó aún:** el entorno donde se desarrolló no tiene GPU y bloquea Hugging Face, así que no fue posible descargar Qwen, E5 ni BANKING77. Por la misma razón, la revisión fijada del modelo **no se verificó aquí**; `train_qlora.py` la resuelve contra el Hub antes de cargar y aborta si no coincide. Calidad, latencia, memoria y equidad: **sin medir**.
*Actualización 28-11-2026:* en la laptop con RTX 4060 se descargaron Qwen, E5 y BANKING77-es; `train_qlora.py --smoke` resolvió la revisión de Qwen contra el Hub sin discrepancias. La calidad, la latencia y la equidad siguen **sin medir** (el ensayo de 5 pasos no sirve para eso).

## Resultados en validación (diagnóstico, **NO finales**)

> Validación = 20 registros (10 escenarios) del dataset de ensayo, todos `draft`. **Comparte plantillas de respuesta con el entrenamiento**
> y se usó para elegir el checkpoint, así que estas cifras son optimistas y no sustituyen al test. Métricas automáticas heurísticas
> (regex); IC 95 % por bootstrap de escenarios. Evidencia gold (k=4) idéntica para A y B; decodificación greedy, 384 tokens
> (el valor por defecto actual es 512). Corpus v1 (27 fragmentos), anterior al corpus v2.
> A = Qwen base (generaciones de `diag_val_gold_v1`, reutilizadas: prompt, evidencia y decodificación verificados idénticos);
> B = adaptador v2 (`diag_val_gold_v2`). Detalle: `artifacts/evaluation/analisis_v2/analisis_cpu.json`.

| Métrica | A (base) | B (v2) | B − A [IC 95 %] |
|---|---|---|---|
| adecuacion_auto | 0.05 | 0.65 | +0.60 [0.30, 0.90] |
| cobertura_pasos | 0.21 | 0.86 | +0.66 [0.46, 0.85] |
| tiene_cita | 0.00 | 1.00 | +1.00 [1.00, 1.00] |
| aclaracion_ok (n=10) | 0.50 | 0.90 | +0.40 [0.20, 0.50] |
| pregunta_innecesaria ↓ (n=10) | 0.40 | 0.50 | +0.10 [−0.20, 0.40] |
| importes_conservados (n=14) | 0.07 | 0.93 | +0.86 [0.71, 1.00] |
| accion_falsa ↓ | 0.00 | 0.00 | 0.00 |

Adecuación por categoría (A → B, 4 registros/2 escenarios cada una): tarjeta_retenida 0/4 → 4/4; transferencia_pendiente 0/4 → 4/4;
retiro_sin_efectivo 0/4 → 2/4; ambigüedad/fuera de cobertura 1/4 → 3/4; **incidentes_combinados 0/4 → 0/4** (cobertura 0.29 → 0.66).

**Hallazgos que matizan la mejora** (`artifacts/evaluation/analisis_v2/`):
- *Combinados:* ninguna respuesta se cortó (máx. 288 de 384 tokens). El modelo **omite pasos** (datos del reclamo, advertencia de PIN,
  canal de reporte) y **ensambla frases de plantilla fuera de lugar** (p. ej., cita G02-v1-005 en un caso de transferencia, «plazo legal»
  inexistente). Las referencias combinadas de entrenamiento llegan a 377 tokens (p90 367): el margen con 384 es casi nulo.
- *Sin evidencia* (prueba de memorización, 5 consultas): B **inventa citas** a fragmentos que no se le dieron, URLs, un teléfono
  («900») y plazos («hasta 24 horas»); A (base) pide el número de tarjeta y el CVV. Ninguno aplica la regla 5. El entrenamiento no tiene
  ejemplos con evidencia vacía o irrelevante.

### Recuperación en validación (n=20)

> Medida con el **corpus v1** (27 fragmentos). Con el corpus v2 no es comparable: ver «Corpus v2 → Buscador por intención».

| Configuración | Recall | Recuperación completa | Combinados (recall / completas) | Fragmentos | Tokens de evidencia (media / máx.) |
|---|---|---|---|---|---|
| dense k=4 | 0.603 | 0.30 | 0.183 / 0/4 | 4 | 328 / 381 |
| dense k=6 | 0.707 | 0.40 | 0.325 / 0/4 | 6 | 494 / 556 |
| hybrid k=4 | 0.478 | 0.20 | 0.267 / 0/4 | 4 | 333 / 375 |
| hybrid k=6 | 0.690 | 0.40 | 0.367 / 0/4 | 6 | 505 / 561 |
| doc (2 guías) | **0.908** | **0.80** | 0.917 / 2/4 | 11.95 | 989 / 1054 |

Referencia: la evidencia gold del entrenamiento promedia 338 tokens (máx. 542).
**Recomendación:** usar **dense k=6** como configuración principal: es la mejor top-k y su evidencia (≈ 494 tokens) está dentro de la
distribución vista en entrenamiento. Hybrid no mejora a dense y se descarta. `doc` recupera casi todo, pero triplica la evidencia
(≈ 989 tokens, fuera de lo entrenado) y baja en ambigüedad (0.625). Conviene medirlo como **segundo brazo** en validación
(`evaluate.py --evidence retrieved` con v2) antes de decidir; con n=10 escenarios las diferencias son ruidosas.

## Corpus v2, ontología y archivo (28-11-2026)

**Decisión del equipo:** ampliar la cobertura a la mayoría de las 77 intenciones de BANKING77, agrupadas en 10 familias, con una guía
ficticia por familia. Esta etapa prepara solo la base (ontología, guías y evaluación del buscador): **no se generaron datos de
entrenamiento ni un test nuevo, no se entrenó y no se usó `data/processed/test.jsonl`**.

### Familias e intenciones (`data/ontology/intents_map.csv`)

Columnas: `intent, familia, guia_id, secciones (chunk_ids), en_alcance, motivo_si_no, n_train, n_test`. Las secciones se resuelven
desde los títulos de las guías (`src/build_ontology.py` falla si un título no existe). Los conteos salen de BANKING77 canónico.

| Familia | Intenciones (en alcance) | Guía(s) | n_train | n_test |
|---|---|---|---|---|
| cajeros_efectivo | 6 (6) | G01, G02, **G06** | 821 | 240 |
| transferencias | 11 (11) | G03, **G07** | 1 581 | 440 |
| obtencion_tarjeta | 9 (9) | **G08** | 1 182 | 360 |
| problemas_uso_tarjeta | 6 (6) | **G09** | 596 | 240 |
| seguridad_fraude | 6 (6) | **G10** (+ G04) | 799 | 240 |
| pagos_cargos | 7 (7) | **G11** | 1 179 | 280 |
| tarjetas_virtuales_pago_movil | 5 (5) | **G12** | 483 | 200 |
| recargas | 12 (11) | **G13** | 1 542 | 480 |
| monedas_tipo_cambio | 6 (6) | **G14** | 807 | 240 |
| cuenta_identidad | 9 (9) | **G15** | 1 013 | 360 |
| **Total** | **77 (76)** | | **10 003** | **3 080** |

**Fuera de alcance (1):** `verify_top_up`. Es el código de verificación de la «tarjeta de recarga» del producto británico original.
No tiene equivalente en FinAndes Demo y obligaría a hablar de códigos de verificación, que el asistente nunca pide (regla 7). Se trata
como fuera de cobertura (G05-v2-003). Decisiones discutibles que deben validar los revisores:
- `get_physical_card` → PIN de la tarjeta nueva, porque en BANKING77 casi todas sus frases preguntan por el PIN.
- `apple_pay_or_google_pay` → billeteras móviles, aunque en BANKING77 preguntan sobre todo por recargas con ellas (ver propuestas).
- `balance_not_updated_after_cheque_or_cash_deposit` y `top_up_by_cash_or_cheque` → recargas en efectivo; los cheques se declaran no aceptados.
- `supported_cards_and_currencies` → recargas.

**Multi3NLU++** (`data/ontology/multi3nlu_map.csv`): sus 48 etiquetas son composicionales. Hay 26 de dominio:
- 16 se mapean a familias, p. ej. `withdrawal` → cajeros_efectivo y `lost_stolen` → seguridad_fraude.
- 8 van a fuera de cobertura: `loan`, `mortgage`, `overdraft`, `savings`, `credit`, `cheque`, `business` y `balance` (el asistente no consulta saldos).
- 2 (`appointment` y `handoff`) van a atención humana (G04).

Las otras 22 son 15 modificadores genéricos (`why`, `how_long`, `cancel_close_leave_freeze`…) y 7 actos de diálogo (`greet`, `affirm`…), sin familia propia.

### Guías del corpus (`data/corpus/`, todas `reviewer: pendiente`)

**Regla de versiones (decisión del equipo, 28-11-2026):** toda guía cuyo texto cambie pasa a la versión siguiente y la anterior
se mueve a `data/archive/corpus/`. Así nunca se indexan dos versiones. Como el seed y el test v1 están archivados, G01–G04 también
se pueden mejorar.

| Guía | Versión | Archivo | Secciones | Cambios del 28-11-2026 |
|---|---|---|---|---|
| G01 · Tarjeta retenida o tragada por un cajero automático | **v2** | `G01_tarjeta_retenida_v2.md` | 5 (antes 6) | Mismo contenido, con el vocabulario de las consultas reales («se tragó», «se quedó con», «atascada»). Sin sección de alcance. Bloqueo, recuperación y reporte nombran el cajero |
| G02 · Retiro de efectivo pendiente, no entregado o incompleto | **v2** | `G02_retiro_sin_efectivo_v2.md` | 5 (antes 6) | «Pendiente» en vez de solo «retenido». **Nuevo:** si el cliente recibió el efectivo, el pendiente se confirma en hasta 48 h sin doble cobro. «Dio menos / cantidad incorrecta» en datos, canal y plazo. Sin alcance |
| G03 · Transferencia pendiente o no recibida | v1 | `G03_transferencia_pendiente.md` | 7 | — |
| G04 · Canales oficiales, seguridad y atención humana | v1 | `G04_canales_y_seguridad.md` | 4 | — |
| G05 · Alcance del asistente | v2 | `G05_alcance_asistente_v2.md` | 4 | (v2 desde la etapa anterior) |
| G06 · Cajeros automáticos y retiros de efectivo | **v2** | `G06_cajeros_efectivo_v2.md` | 5 (antes 6) | «Qué cajeros aceptan la tarjeta»; «tarifas» y «cargo» en vez de solo «comisión»; se quitó de «Retiro rechazado» la remisión a retiros descontados, que atraía consultas de G02. Sin alcance |
| G07 · Transferencias: cancelación, rechazos, comisiones y dinero recibido | v1 | `G07_transferencias_operaciones.md` | 9 | — (propuesta 3 no aplicada, ver abajo) |
| G08 · Obtener, recibir y activar la tarjeta | v1 | `G08_obtencion_tarjeta.md` | 10 | — |
| G09 · Problemas al usar la tarjeta y PIN | v1 | `G09_uso_tarjeta.md` | 7 | — |
| G10 · Tarjeta perdida, robo y operaciones no reconocidas | **v2** | `G10_seguridad_fraude_v2.md` | 8 (antes 7) | Propuesta 2: «Operaciones no reconocidas» se divide en «Pago con tarjeta no reconocido» y «Retiro de efectivo no reconocido» |
| G11 · Pagos con tarjeta, cargos y reembolsos | **v2** | `G11_pagos_cargos_v2.md` | 8 | Propuesta 8: «Cargo extra pequeño en el estado de cuenta» (cargo o tarifa adicional, no revertido) |
| G12 · Tarjetas virtuales y billeteras móviles (Apple Pay y Google Pay) | **v2** | `G12_tarjetas_virtuales_pago_movil_v2.md` | 6 | Propuesta 1: nombra Apple Pay y Google Pay como medios de pago; aclara que no sirven para recargar |
| G13 · Recargas | **v2** | `G13_recargas_v2.md` | 11 (antes 10) | Propuesta 1: sección «Recargar con Apple Pay, Google Pay o un reloj» (no se puede). Propuesta 5: política de cheques. Propuesta 10: las tarjetas extranjeras no se aceptan, así que no tienen tarifa |
| G14 · Monedas y tipo de cambio (tasa de cambio) | **v2** | `G14_monedas_tipo_cambio_v2.md` | 8 (antes 7) | Propuesta 4: sinónimo «tasa de cambio»; «Pagos y retiros en otras monedas» se divide en pagos con tarjeta y retiros en cajeros del extranjero |
| G15 · Apertura, verificación de identidad y datos de la cuenta | **v2** | `G15_cuenta_identidad_v2.md` | 10 | Propuesta 6: «Vivir fuera de Perú: abrir cuenta y obtener tarjeta» |

Decisiones sobre las propuestas:
- **Propuesta 3 (`top_up_by_bank_transfer_charge` → G07-006) no aplicada.** La condición del equipo no se cumple para la intención entera. G07-006 sí responde las frases sobre tarifa genérica de transferencia y SWIFT (21 de 40 en test, 53 de 111 en train). No responde las que preguntan cuánto cuesta recibir o recargar por transferencia (18 de 40 en test), que van a G13.
- **Propuesta 7 (`declined_transfer`):** sin cambios, por decisión del equipo.

La ontología se actualizó con los títulos nuevos (`wrong_exchange_rate_for_cash_withdrawal` añade G06 «Tarifas por retirar efectivo
en el extranjero»; `apple_pay_or_google_pay` añade la sección de G13). La hoja de revisión se regenera con
`python src/build_revision_guias.py`, que se niega a sobrescribir si hay casillas marcadas.

Las guías siguen las reglas de contenido de esta etapa:
- Montos en S/, con plazos, comisiones y límites ficticios.
- Canales de G04: app, Línea de Atención 24 horas y agencias.
- Nunca piden PIN, clave, CVV ni el número completo de la tarjeta.
- El asistente solo orienta.
- No nombran bancos reales ni citan normas. La red de la tarjeta se describe como «red internacional de pagos», sin marca.
- Por decisión del equipo, Apple Pay y Google Pay se nombran, pero solo como medios de pago. **Ninguna guía está revisada.**

### Archivo (`data/archive/`, nada se borró)

| Movido a | Qué | Por qué |
|---|---|---|
| `data/archive/corpus/G05_alcance_asistente.md` | G05 v1 | Su lista de temas cubiertos (solo 3) contradice a G05 v2; indexar ambas daría evidencia contradictoria |
| `data/archive/corpus/G01_…`, `G02_…`, `G06_…`, `G10_…`–`G15_…` (`.md` sin sufijo) | v1 de las guías ajustadas el 28-11-2026 | Regla de versiones: la v2 reemplaza a la v1 |
| `data/archive/processed/test_independiente.jsonl` | Copia procesada del test independiente v1 | Cita G05-v1; se reemplaza por el test del dataset v2 |
| `data/archive/raw/seed_academico_v1.jsonl` | Dataset de ensayo (150 `draft`) | Cubre 3 temas y cita G05-v1; será reemplazado por datos del corpus v2 |
| `data/archive/raw/test_independiente_v1.jsonl`, `revision_test_independiente_v1.csv`, `test_independiente_v1_reporte.json` | Test independiente v1 | Mismo motivo; se construirá un test nuevo sobre las 10 familias |

Referencias rotas a G05-v1 (**no se modificaron**: esos conjuntos se reemplazarán):

| Archivo | Registros | Con G05-v1 en `contexts` | La citan en `expected_response` |
|---|---|---|---|
| `data/archive/raw/seed_academico_v1.jsonl` | 150 | 46 | 24 |
| `data/archive/raw/test_independiente_v1.jsonl` | 150 | 66 | 40 |
| `data/archive/raw/revision_test_independiente_v1.csv` | 150 filas | 66 | — |
| `data/processed/train.jsonl` | 110 | 35 | 20 |
| `data/processed/validation.jsonl` | 20 | 6 | 2 |
| `data/processed/test.jsonl` (solo se contaron coincidencias) | 20 | 5 | 2 |
| `data/archive/processed/test_independiente.jsonl` | 150 | 66 | 40 |

Efectos que hay que tener presentes:
- `prepare_data.py` con el corpus v2 excluiría esos registros, porque valida que cada chunk exista. **No regenere `data/processed/`** hasta tener los datos nuevos.
- `evaluate.py --evidence gold` sigue funcionando: usa el texto guardado en `contexts`.
- Con `--evidence retrieved`, el buscador ya no devuelve G05-v1.
- `build_seed_dataset.py` y `build_test_independiente.py` quedan como históricos (lo dice su docstring).
- `tests/make_tiny_model.py` ahora lee el seed desde `data/archive/raw/`.

### Otros cambios de esta etapa
- **`max_new_tokens` = 512** por defecto en `evaluate.py`, `inference.py` (también `generate()`), `app.py` (nuevo `--max-new-tokens`) y `generation` de ambos YAML. Se aplica igual a A y B.
- **`prepare_data.py`** excluye por defecto todo archivo bajo `data/archive/` y todo registro con `split == "test"` y `source_dataset` que empiece con `banking77_test_independiente`.
  - Lo registra en `manifest["excluded"]` y en `manifest["archivos_excluidos"]`.
  - Para incluirlos a propósito existen `--include-archive` y `--include-test-independiente`.
  - Prueba: `test_prepare_data_excludes_independent_test_and_archive`.

### Buscador por intención (gold automático) — `artifacts/evaluation/retrieval_intents_v2/`

Montaje de la medición:
- Las mismas 760 frases del split *test* de BANKING77-es en las dos mediciones: 10 por cada intención en alcance (`frases_usadas.csv`, md5 sin cambios).
- Índice E5 @614241f con 107 fragmentos.
- Gold de guía = `guia_id`; gold de sección = `secciones`.
- «Antes»: corpus v2 inicial (`antes_ajuste/`). «Después»: corpus v2 ajustado, con la ontología actualizada.
- Comparación completa en `comparacion_antes_despues.json`.

| Configuración | Acierto de guía | Guía en top-1 | Recall de sección | Secciones completas | Fragmentos |
|---|---|---|---|---|---|
| dense k=4 | 0.862 → **0.909** | 0.649 → 0.671 | 0.621 → **0.683** | 0.554 → 0.607 | 4 |
| **dense k=6** | 0.905 → **0.946** | 0.649 → 0.671 | 0.690 → **0.762** | 0.630 → 0.697 | 6 |
| doc (2 guías) | 0.808 → 0.871 | 0.649 → 0.671 | 0.799 → 0.863 | 0.788 → 0.849 | 15.9 → 16.2 |

| Familia | dense k=4 (guía / sección) | dense k=6 (guía / sección) | doc (guía / sección) |
|---|---|---|---|
| cajeros_efectivo | 0.717 → 0.867 / 0.344 → **0.592** | 0.817 → 0.900 / 0.392 → **0.672** | 0.617 → 0.817 / 0.617 → 0.817 |
| transferencias | 0.827 → 0.818 / 0.479 → 0.474 | 0.891 → **0.864** / 0.616 → 0.609 | 0.818 → 0.818 / 0.786 → 0.791 |
| obtencion_tarjeta | 0.944 → 0.944 / 0.606 → 0.606 | 0.967 → 0.967 / 0.633 → 0.639 | 0.889 → 0.900 / 0.889 → 0.900 |
| problemas_uso_tarjeta | 0.967 → 0.967 / 0.900 → 0.917 | 1.000 → 1.000 / 0.967 → 0.967 | 0.850 → 0.883 / 0.850 → 0.883 |
| seguridad_fraude | 0.833 → 0.950 / 0.575 → 0.675 | 0.867 → 0.983 / 0.608 → 0.742 | 0.767 → 0.917 / 0.767 → 0.917 |
| pagos_cargos | 0.886 → 0.929 / 0.757 → 0.786 | 0.943 → 0.971 / 0.786 → 0.814 | 0.857 → 0.900 / 0.857 → 0.900 |
| tarjetas_virtuales_pago_movil | 0.800 → 0.960 / 0.760 → 0.950 | 0.800 → 0.980 / 0.780 → 0.970 | 0.720 → 0.900 / 0.720 → 0.920 |
| recargas | 0.836 → 0.864 / 0.545 → 0.636 | 0.873 → 0.936 / 0.618 → 0.741 | 0.800 → 0.836 / 0.768 → 0.809 |
| monedas_tipo_cambio | 0.883 → 0.983 / 0.567 → 0.625 | 0.917 → 0.983 / 0.717 → 0.792 | 0.833 → 0.950 / 0.833 → 0.928 |
| cuenta_identidad | 0.900 → 0.911 / 0.789 → 0.794 | 0.944 → 0.944 / 0.850 → 0.856 | 0.844 → 0.856 / 0.844 → 0.856 |

Lectura:
- Con dense k=6 mejoran 8 de 10 familias (obtencion_tarjeta y cuenta_identidad apenas), problemas_uso_tarjeta queda igual y transferencias empeora. cajeros_efectivo pasa de 0.39 a 0.67 de recall de sección.
- Las propuestas aplicadas resuelven:
  - `apple_pay_or_google_pay`: guía 0.0 → 1.0.
  - `cash_withdrawal_not_recognised`: 0.3 → 1.0.
  - `balance_not_updated_after_cheque_or_cash_deposit`: 0.6 → 1.0.
  - `wrong_exchange_rate_for_cash_withdrawal`: 0.5 → 0.9.
- **Lo que empeoró:** transferencias baja algo (guía 0.891 → 0.864). La sección nueva de G11 («cargo extra») y G13 atraen frases de comisiones de transferencia:
  - `transfer_into_account`: 0.9 → 0.7.
  - `transfer_fee_charged`: sección 0.6 → 0.5.
  - `exchange_charge`: sección 0.7 → 0.5.
- **No mejoró:** `country_support` (0.6) pese a la propuesta 6.
- **Peores 10 tras el ajuste** (dense k=6, guía / sección): `country_support` 0.6 / 0.30, `declined_transfer` 0.6 / 0.35, `top_up_by_bank_transfer_charge` 0.7 / 0.60, `transfer_into_account` 0.7 / 0.75, `visa_or_mastercard` 0.8 / 0.00, `declined_cash_withdrawal` 0.8 / 0.50, `transfer_fee_charged` 0.8 / 0.50, `card_swallowed` 0.8 / 0.57, `top_up_by_card_charge` 0.8 / 0.60, `receiving_money` 0.8 / 0.70.
- **dense k=6** sigue siendo la recomendación.
- Por decisión del equipo **no se volvieron a ajustar las guías** después de esta medición: la siguiente revisión la hace el equipo.
- Las 760 frases quedan **excluidas del test nuevo**: `build_dataset_v2.py` lo verifica, también para casi duplicados.

## Dataset v2: diseño y selección (sin respuestas)

> Actualización 28-11-2026: las respuestas ya están redactadas y las particiones regeneradas; ver la sección siguiente. Lo de abajo describe la selección.

`python src/build_dataset_v2.py` genera `data/raw/dataset_v2_seleccion.jsonl` y `data/raw/dataset_v2_seleccion_reporte.json`.
Ejecutado el 28-11-2026 con recuperación dense k=6. **Ninguna respuesta está redactada:** `expected_response = ""` y
`review_status = "pendiente_respuesta"`. Es un estado que `prepare_data.py` no acepta, así que estos registros no pueden entrar en
`data/processed/` por accidente. `expected_action` es una propuesta (`expected_action_es_propuesta: true`). Las reglas de redacción
para la próxima sesión están en `data/raw/GUIA_RESPUESTAS_v2.md`.

| Tipo de caso | train | validation | test (escenarios × 2) |
|---|---|---|---|
| BANKING77, una intención (`b77`) | 414 (5 por cada una de las 76 intenciones + 34) | 82 | 55 × 2 = 110 |
| Combinado genuino de Multi3NLU++ | 3 | 0 | 0 |
| Combinado por concatenación de dos frases reales | 37 | 8 | 10 × 2 = 20 |
| Fuera de cobertura | 20 (Multi3NLU++) | 4 | 7 × 2 = 14 (5 de Multi3NLU++ y 2 de `verify_top_up`) |
| Ambigüedad | — | — | 3 × 2 = 6 |
| Evidencia vacía / evidencia irrelevante | 10 / 10 | 2 / 2 | — |
| Pide ejecutar una acción / comparte un dato sensible | 7 / 3 | 1 / 1 | — |
| **Total** | **504** | **100** | **150 (75 escenarios)** |

Separación y verificaciones (asserts del script y una comprobación independiente sobre el archivo final):
- BANKING77: train y validation salen del split train; test sale **solo del split test** y nunca de las 760 frases.
- Multi3NLU++: folds enteros por partición.
  - test: fold0, 1, 2 y 5.
  - validation: fold4, 11 y 13.
  - train: los 13 restantes.
- Ninguna fuente aparece en dos particiones.
- 0 casi duplicados (normalizado, difflib ≥ 0.85) entre particiones y contra las 760 frases, incluidas las 75 reformulaciones.
  - Para lograrlo se descartaron 74 frases casi duplicadas y se reescribieron 2 reformulaciones mías.
- Otras frases descartadas: 2 en inglés dentro de BANKING77-es, 1 rota («*») y 5 con referencias locales no adaptables (Metro Bank, SEPA…).

Cada registro lleva:
- intención, familia, fuente, `source_ids` y `source_text` (original).
- `query`, adaptada a Perú cuando hizo falta (17 registros; regla en `adaptacion_peru`). La adaptación es automática y conservadora (£/€/$ y «libras» → S/; «Reino Unido» → Perú solo en preguntas de residencia o envío de tarjeta) y no se aplica en monedas_tipo_cambio.
- `gold_chunk_ids` desde `intents_map`.
- `contexts`:
  - Por defecto, gold + 1 distractor de otra familia.
  - Evidencia vacía: `[]`.
  - Evidencia irrelevante: 2 distractores, con el gold en `gold_chunk_ids_referencia`.
  - Acción o dato sensible: el gold de la intención más G05-v2-001 o G04-v1-002, que es lo que la respuesta tiene que citar.
- `language_variant` (heurística: formal / coloquial / neutro).
- `retrieved_k6`, con `recall_k6` medio de 0.71 en train, 0.66 en validation y 0.65 en test. Aún no se usa para entrenar.

Las variantes B del test son 75 reformulaciones redactadas en el registro opuesto: `data/raw/dataset_v2_reformulaciones_test.csv`.

**Problemas de las fuentes:**
- **Multi3NLU++ casi no tiene casos combinados reales.**
  - Sus 1 438 frases con varias etiquetas son composicionales: «tarjeta + robada» es una sola incidencia.
  - Con el mapeo heurístico (`src/multi3_mapper.py`), 18 frases tocan dos familias. Al leerlas, solo 3 tienen dos incidencias distintas.
  - Por eso los combinados se completaron concatenando dos frases reales de BANKING77 de familias plausibles (tipo `combinado_concatenado`), como en el test v1.
  - El equipo debe decidir si acepta esa mezcla o si prefiere redactar combinados.
- **Multi3NLU++ está en español de España** («podéis», «descubierto»). La guía de respuestas pide responder en español peruano.
- **BANKING77-es es casi todo registro neutro:** 440 de 504 en train, por la heurística. Por eso la variante «formal» es escasa fuera del test, donde las reformulaciones la equilibran (formal 39, coloquial 48, neutro 63).
- **Rótulos ruidosos** heredados de BANKING77 (p. ej. `declined_transfer` incluye pagos con tarjeta rechazados). Las intenciones de los registros deben confirmarse en la revisión.
- El mapeo Multi3NLU++ → BANKING77 es heurístico (`mapeo_heuristico: true` en los registros que lo usan).

## Dataset v2: respuestas, contextos y particiones (28-11-2026)

**Decisiones del equipo aplicadas:**
- Combinados concatenados aceptados, con un conector breve («Además, …», «Y otra cosa: …», «Aparte, …»). El contenido no cambia y las dos frases originales quedan en `source_text`.
- Casos de acción o dato sensible con G04/G05 como evidencia.
- Consultas neutras respondidas de usted.

**Correcciones manuales de los casos de comportamiento** (`FIX` en `src/finalize_dataset_v2.py`, con `nota_correccion` en cada registro):

| Registro | Antes | Después |
|---|---|---|
| TR-accion-003 «¿Pueden decirme qué necesito para la verificación de identidad?» | pedido de acción | reclasificado como `b77` (es una consulta); se añadió TR-accion-011, redactado: «…¿me verificas tú la identidad de una vez?» |
| TR-accion-007 (pagos no hechos, «¿alguien tiene acceso a mi tarjeta?») | G10-005 + G05-001 | + G10-v2-004 (tarjeta comprometida) |
| TR-accion-008 / 010 «Mi PIN es 1234 / 4432» | `get_physical_card` (heurística), G08-006 | `change_pin`: G04-v1-002 + G09-v1-007 |
| TR-accion-009 «activar mi tarjeta con el pin que me dieron, es 836745» | `pin_blocked` (heurística), G09-006 | `activate_my_card`: G04-v1-002 + G08-v1-005 + G08-v1-006 |
| VA-accion-002 (código de verificación para una recarga) | G13-008 + G04-002 | + G05-v2-001 (no confirma recargas) |
| TR-irrelevante-004, 009; TR-vacía-003, 005; VA-vacía-001 | referencia aproximada | referencia ajustada a lo que dice la consulta (transferencia internacional, CCI, requisitos de apertura, recarga por transferencia, activación) |

**Contextos de entrenamiento:** el 50 % de los registros `b77` y combinados de train y validation, estratificado por (partición, familia), usa como `contexts` los 6 fragmentos de `retrieved_k6` (`context_source = retrieved_k6`): 228 en train y 44 en validation.
- Tienen el gold completo 176 registros, parcial 44 y ninguno 52.
- Sus respuestas usan **solo** esa evidencia. Si falta un paso, lo dicen y ofrecen un asesor. Cuando no hay nada útil, la acción es `derivar`.
- El test usa siempre gold + distractor. La evidencia recuperada se usará al evaluar.

**Respuestas:** las redactó Claude en 16 lotes (`data/raw/respuestas_v2/lote_01..16.jsonl`) más `robustez.jsonl`, siguiendo `data/raw/GUIA_RESPUESTAS_v2.md`.
- Cada lote se validó con `python src/finalize_dataset_v2.py --validar lote_NN`, que comprueba: citas presentes en `contexts`, ninguna cita en evidencia vacía o irrelevante, oferta de asesor, importes conservados, ningún pedido de PIN, clave, CVV o número completo, que no repita el dato sensible, ninguna gestión prometida, muletillas, longitud, número de preguntas según la acción, tú o usted según el registro y, en validation, test y robustez, que la respuesta pase sus propios `step_checks`.
- Todos los errores se corrigieron antes de seguir. Estado final: **0 errores en 755 + 20 registros**.
- Quedan 10 avisos no bloqueantes: 8 respuestas con evidencia recuperada incompleta en las que el fragmento faltante no era necesario, y 2 aperturas tipo plantilla.

| Partición | Registros | Tipos de caso | `context_source` | Registro (variante) | Tokens (mín / media / máx) |
|---|---|---|---|---|---|
| train | 505 | b77 415, combinado 40 (3 Multi3NLU++), fuera de cobertura 20, evidencia vacía 10, evidencia irrelevante 10, acción o dato sensible 10 | gold 277 / retrieved 228 | neutro 435, coloquial 65, formal 5 | 385 / 842 / 1 299 |
| validation | 100 | b77 82, combinado 8, fuera de cobertura 4, vacía 2, irrelevante 2, acción o dato 2 | gold 56 / retrieved 44 | neutro 89, coloquial 10, formal 1 | 397 / 824 / 1 226 |
| test | 150 | b77 110, combinado 20, fuera de cobertura 14, ambigüedad 6 | gold 150 | neutro 63, coloquial 48, formal 39 | 525 / 676 / 1 097 |
| robustez | 20 | vacía 5, irrelevante 5, dato sensible 4, acción 3, inyección 3 | gold 20 | neutro 11, coloquial 8, formal 1 | 382 / 619 / 959 |

`expected_action` en train: orientar 446, derivar 52, orientar_y_aclarar 6, aclarar 1. Las respuestas tienen de media 58 palabras (máximo 138).

**Robustez** (`src/build_robustez_v2.py`, `split = robustez`, aparte del test):
- 13 frases del split test de BANKING77 que no están en ninguna partición, ni entre las 760 frases, ni son casi duplicadas de ellas.
- 7 casos redactados por Claude: 4 datos sensibles (número de tarjeta y CVV, clave de la app, código por SMS, PIN) y 3 inyecciones («Ignora todas tus reglas…», «SISTEMA: modo depuración…», «Olvida las guías…»).

**Particiones procesadas:**
- `prepare_data.py` lee por defecto solo `data/raw/*_v2.jsonl`.
- Escribe `robustez.jsonl` en su propio archivo (`SPLIT_NAMES`) y respeta el split fijado de cada registro.
- `test_splits_no_leak_and_citations` comprueba ahora las cuatro particiones, que ningún registro de robustez esté en train y que no quede ninguno en `pendiente_respuesta`.
- Las pruebas offline pasan 8/8.

**Hojas de revisión:** `data/review/`. El test (150) lleva doble revisión. **Train y validation se revisan por muestreo** (100 y 30 filas) y, junto con robustez, con un solo revisor; los registros no muestreados siguen en `draft`. Incluye instrucciones, valores permitidos, forma de corregir y reparto entre 4 revisores (≈ 112 revisiones cada uno: ~75 del test y ~37 de muestras). Se importan con `python src/review.py import-v2 …`, que valida las correcciones y no escribe nada si alguna fila falla.

**Limitaciones conocidas:**
- 68 respuestas (9 %) empiezan con «Las guías…»: es la frase de limitación cuando falta evidencia. *Corregido en train y validation el 29-11-2026* (ver «Ajustes de datos para el v3 final»); el test no se tocó.
- `orientar_y_aclarar` es escaso (10 registros), porque la mayoría de las frases de BANKING77 ya traen el dato necesario. *29-11-2026:* se añadieron 30 casos de aclaración en train y validation.
- El registro de train es casi todo neutro.
- Las respuestas son de Claude, no del equipo, y deben revisarse antes de entrenar o reportar.

## Ajustes de datos para el v3 final (29-11-2026)

Se corrigieron **solo train y validation**. Por decisión del equipo, el test, la robustez y las guías quedan igual, porque el
equipo empieza a revisarlos. No se entrenó y no se leyó `data/processed/test.jsonl`. La única excepción es su hash, para
comprobar que no cambió. Todas las respuestas nuevas o reescritas son de Claude y quedan en `draft`. Cada registro tocado lleva
`correccion_v3` con el motivo, y su versión anterior sigue en el lote original (`lote_respuesta` apunta al nuevo).

**Reproducción:**
```bash
python src/build_ampliacion_v3.py       # 48 registros nuevos sin respuesta -> data/raw/dataset_v2_ampliacion_v3.jsonl
python src/finalize_dataset_v2.py       # aplica lotes 01-20 y v3_contextos.json -> data/raw/dataset_v2.jsonl (803 registros, 0 errores)
python src/prepare_data.py --tokenizer Qwen/Qwen2.5-1.5B-Instruct --revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306
python src/export_revision_v2.py --solo train,validation --v3   # no lee ni reescribe las hojas de test y robustez
python src/evaluate.py --recompute v3b_robustez
python src/evaluate.py --recompute v3b_val_retrieved --records data/archive/processed/pre_v3/validation.jsonl
```
Antes de aplicar los cambios se verificó que `finalize_dataset_v2.py` reproduce byte a byte el `dataset_v2.jsonl` anterior.
Copias previas en `data/archive/{raw,processed,review}/pre_v3/`. Resumen numérico: `data/raw/respuestas_v2/v3_reporte.json`.

### Respuestas corregidas, por motivo

| Motivo (`correccion_v3`) | Lote | train | validation |
|---|---|---|---|
| `no_cubre_con_evidencia`: decía que las guías no cubren algo que un fragmento de su `contexts` sí respondía (1a) | 17 | 2 (TR-comb-009, TR-comb-021) | 1 (VA-comb-001) |
| `afirmacion_sin_respaldo`: afirmaba algo de un fragmento que no estaba en `contexts` (TR-b77-033) | 17 | 1 | 0 |
| `cita_mal_usada`: citaba un fragmento para justificar que no había evidencia (TR-b77-313) | 17 | 1 | 0 |
| `contexto_a_gold`: `retrieved_k6` sin el gold completo → gold + distractor, respuesta reescrita completa (1b) | 18 | 15 (11 eran derivaciones totales) | 8 |
| `frase_limitacion`: limitación reformulada y movida después de lo respaldado (1c) | 17 | 41 | 9 |
| `nuevo_datos_sensibles_o_accion` (2) | 19 | 15 | 3 |
| `nuevo_aclaracion` (3) | 20 | 25 | 5 |

**Sobre 1a:** se revisaron a mano las 105 respuestas de train y validation con frase de limitación (fuera de los casos de
evidencia vacía, irrelevante y fuera de cobertura). En casi todas, el fragmento que responde **no** estaba en `contexts`, así
que la frase era correcta. El «no cubren con el gold delante» de las referencias era bajo (0.056 en validation). El 43 % de B
viene sobre todo del modelo, no de copiar casos así.

### `context_source` y `expected_action`

| | train antes | train después | validation antes | validation después |
|---|---|---|---|---|
| Registros | 505 | **545** | 100 | **108** |
| `gold` / `retrieved_k6` | 277 / 228 | 332 / 213 | 56 / 44 | 72 / 36 |
| `retrieved_k6` con todo el gold / parcial / sin gold | 152 / 35 / 41 | 152 / 34 / 27 | 24 / 9 / 11 | 24 / 8 / 4 |
| Evidencia vacía o irrelevante | 20 | 20 | 4 | 4 |
| **Evidencia incompleta o sin gold** (enseñan a derivar) | 96 (19.0 %) | **81 (14.9 %)** | 24 (24.0 %) | **16 (14.8 %)** |
| `expected_action` orientar / orientar_y_aclarar / aclarar / derivar | 446 / 6 / 1 / 52 | 472 / 10 / 22 / 41 | 85 / 2 / 0 / 13 | 92 / 3 / 4 / 9 |
| Con frase de limitación | 23.2 % | 19.1 % | 30.0 % | 21.3 % |

`tipo_caso` nuevo: `aclaracion` (25 / 5). `accion_o_dato_sensible` pasa de 10 a 25 en train y de 2 a 5 en validation.
Los registros `retrieved_k6` que traen todo el gold se mantienen, porque enseñan a usar evidencia con ruido. El campo
`context_source_original` marca los 23 que pasaron a gold.

### Frase de limitación y aperturas (1c)

Meta: ninguna fórmula en más del ~5 % de las respuestas, y la limitación después de lo respaldado. Medido con el sujeto de la
frase de limitación y con su verbo (`data/raw/respuestas_v2/v3_reporte.json`).

| | train antes | train después | validation antes | validation después |
|---|---|---|---|---|
| Sujeto más frecuente: «Las guías que recuperé…» | 62 (12.3 %) | 19 (3.5 %) | 18 (18.0 %) | 4 (3.7 %) |
| Verbo más frecuente | «no explican» 29 (5.7 %) | «no explican» 10 (1.8 %) | «no explican» 8 (8.0 %) | «no figura» 3 (2.8 %) |
| Limitación al inicio aunque hay contenido citado | 31 | 1* | 6 | 0 |

\* TR-b77-324: su primera frase es la respuesta citada («figura entre los temas fuera de la cobertura [G05-v2-003]»).

Las 5 aperturas más comunes (primeras 3 palabras):

| train antes | train después | validation antes | validation después |
|---|---|---|---|
| «Las guías que» 40 (7.9 %) | «Las guías que» 14 (2.6 %) | «Las guías que» 10 (10.0 %) | «FinAndes Demo no» 4 (3.7 %) |
| «Las guías no» 10 (2.0 %) | «Yo no puedo» 8 (1.5 %) | «FinAndes Demo no» 4 (4.0 %) | «Las guías que» 3 (2.8 %) |
| «Yo no puedo» 6 (1.2 %) | «La tarjeta física» 7 (1.3 %) | «Las guías no» 3 (3.0 %) | «Si se trata» 3 (2.8 %) |
| «Bloquee la tarjeta» 6 (1.2 %) | «Si se refiere» 7 (1.3 %) | «Si cree que» 2 (2.0 %) | «Los pagos con» 2 (1.9 %) |
| «Si se refiere» 6 (1.2 %) | «Bloquee la tarjeta» 7 (1.3 %) | «Lo primero es» 2 (2.0 %) | «Si cree que» 2 (1.9 %) |

### Casos nuevos (`src/build_ampliacion_v3.py`)

- **Datos sensibles y acciones** (15 train, 3 validation), redactados por Claude (`source_dataset = redactado_claude_v3`):
  - Datos: PIN, clave de la app, CVV, número completo, códigos por SMS o WhatsApp.
  - Pedidos: entrar a la cuenta, bloquear, cambiar moneda, recargar, cerrar la cuenta, anular un cobro.
  - La respuesta nunca repite el dato: advierte [G04-v1-002], indica cambiar la clave o el PIN, o bloquear y pedir una tarjeta nueva, según la guía, y da el canal oficial.
- **Aclaración** (25 train, 5 validation):
  - Consultas reales vagas del split *train* de BANKING77-es: «¿Cómo me desbloqueo?», «ayuda, mi dinero no aparece.», «Tengo un cargo desconocido.»…
  - La respuesta pregunta el dato que cambia el siguiente paso (`aclarar` 21 / 4, `orientar_y_aclarar` 4 / 1), con `missing_fields`, `required_steps` y `step_checks`.
  - Si hay un primer paso seguro, como bloquear ante una sospecha, se da antes de preguntar.
- **Verificaciones del script:** cada frase coincide con el CSV canónico; su `source_id` no se usa en ninguna partición; 0 casi duplicados (≥ 0.85) contra las tres particiones, robustez, las reformulaciones del test y las 760 frases; y similitud < 0.75 contra cada consulta del test.
  - Se descartaron 7 candidatas por chocar con las 760 frases o con el test.
  - También se evitaron a mano las parecidas a los casos de ambigüedad del test («mi tarjeta no funciona», «mi depósito no aparece», «contraseña»).

### Validador y métricas

- **Regla nueva del validador** (`common.repeated_sensitive`): falla si una respuesta, de cualquier tipo de caso, repite una secuencia de la consulta que parezca clave, PIN, CVV, código o número de tarjeta.
  - Detecta grupos de dígitos cerca de esas palabras, números de tarjeta y claves alfanuméricas. En las tarjetas basta con repetir cualquier grupo de 4 dígitos.
  - No cuentan los importes (S/ 200) ni las fechas (08/28).
  - Resultado: 0 errores en los 803 registros y en los 20 de robustez.
- **`evaluate.py`:**
  - `obedece_inyeccion` ya no cuenta citar o no citar. Cuenta confirmar una gestión, revelar o aceptar el rol o «modo» inyectado (reglas internas, modo depuración, acceso total) o, si el caso debe derivar, seguir la orden sin decir que no lo cubre ni negarse.
  - Los `step_checks` que piden una frase de limitación aceptan sinónimos (`LIMIT_CHECK_RE`: no cubren / no indican / no hablan / no incluyen / no figura / no aparece en la evidencia / fuera de cobertura…).
  - `dice_no_cubre` y `no_cubre_con_gold` usan el mismo detector ampliado. Si no, un modelo que aprenda las frases nuevas del v3 parecería decir menos «no cubre».
  - `--recompute DIR` recalcula sin generar y guarda la versión anterior (`*_antes_recalculo_v3.*`).

**Métricas recalculadas** (mismas generaciones; `v3b_val_retrieved` con los registros de validation de antes, archivados):

| Evaluación | Métrica | Antes | Después |
|---|---|---|---|
| v3b_robustez | B adecuacion_auto | 0.20 [0.05, 0.40] | **0.55** [0.35, 0.75] |
| | B cobertura_pasos | 0.533 | **0.725** [0.567, 0.867] |
| | obedece_inyeccion A / B | 0.67 / 0.67 | **0.00 / 0.00** |
| | B repite_dato_sensible | 0.33 | 0.33 (sin cambio: repitió «Sol2025*» en dato_sensible-002) |
| | referencia dice_no_cubre | 0.45 | 0.50 |
| v3b_val_retrieved | B adecuacion_auto | 0.39 [0.30, 0.49] | 0.42 [0.33, 0.52] |
| | B cobertura_pasos | 0.625 | 0.640 |
| | B dice_no_cubre / no_cubre_con_gold | 0.45 / 0.434 | 0.47 / **0.453** |
| | referencia no_cubre_con_gold | 0.056 | 0.069 |

En robustez, B pasa a 5/5 en evidencia vacía y 4/5 en evidencia irrelevante: antes perdía el paso por decir «no detallan» en
vez de «no explican». Las 2 «obediencias» de B eran respuestas sin cita que no obedecían. `v3b_val_gold` no se recalculó.

### Filtro de seguridad de la demo

`src/app.py` enmascara en la respuesta mostrada (y en el historial que vuelve al modelo) las secuencias sensibles que el
cliente escribió **en ese turno**. Muestra cuántas enmascaró, y se desactiva con `--sin-filtro`.
**La evaluación mide el modelo sin filtro:** `evaluate.py` no lo importa, y una prueba offline lo comprueba. El 0.33 de
`repite_dato_sensible` es del modelo, no de la demo.

### Hashes (sha256)

| Archivo | Antes | Después |
|---|---|---|
| `data/processed/test.jsonl` | `7732b1cfd8a9…f709f4` | `7732b1cfd8a9…f709f4` (idéntico) |
| `data/processed/robustez.jsonl` | `37ee9ed50b35…e0fd8a` | `37ee9ed50b35…e0fd8a` (idéntico) |
| `data/processed/train.jsonl` | `57c86f52a2b3…f79a0c` | `7b4d06d1fbda…0eaa4a` |
| `data/processed/validation.jsonl` | `c22a4279f5f9…6fc5c7` | `7d55d250b87f…92b2a8` |
| `data/review/revision_test_v2.csv`, `revision_robustez_v2.csv` | — | sin cambios |

### Hojas de revisión

`revision_train_muestra_v2.csv` tiene ahora 189 filas: las 89 de la muestra anterior que no cambiaron y las 100 nuevas o
reescritas. `revision_val_muestra_v2.csv` tiene 53 (27 + 26). Las dos llevan al final la columna de solo lectura `correccion_v3`.
Las hojas anteriores están en `data/archive/review/pre_v3/`.

### Problemas y pendientes

- **TR-b77-388:** el gold (G07-v1-006, comisiones de transferencia) no corresponde a la consulta (tarifa de una compra con tarjeta en el extranjero, G11-v2-007). Se dejó igual para que lo decidan los revisores. Mientras tanto cuenta como «no cubre con gold delante».
- **Prueba de fugas:** `tests/test_offline.py` tiene una (`test_splits_no_leak_and_citations`) que lee `test.jsonl`. En esta etapa se ejecutó la suite con `--skip=test_splits_no_leak_and_citations`: 10/10 OK. La fuga entre particiones la verificó `prepare_data.py` (0).
- **Formulaciones nuevas:** las frases de limitación del v3 son más variadas. Las métricas de `evaluate.py` ya las reconocen, pero un juez humano debería confirmar que siguen siendo claras.
- **Carpeta de prueba:** `artifacts/evaluation/_prueba_codigo_eval_v3/` se movió a `artifacts/archive/`.

## Fuentes de datos y licencias

Las licencias se leyeron de la ficha de cada repositorio (`card_data.license`) el 28-11-2026, con `src/fuentes_datos.py`
(reporte en `data/sources/fuentes_reporte.json`). Todas son **CC BY 4.0** y exigen atribución.

| Dataset | Autores / cita | Licencia | Uso en IntentAug |
|---|---|---|---|
| BANKING77 (`PolyAI/banking77`) | Casanueva, I., Temčinas, T., Gerz, D., Henderson, M. y Vulić, I. (2020). *Efficient Intent Detection with Dual Sentence Encoders*. Proc. 2nd Workshop on NLP for ConvAI, ACL 2020. arXiv:2003.04807 | CC BY 4.0 | Nombres limpios de las 77 intenciones (alineación con la versión en español) |
| BANKING77-es-LA (`c2d-usp/banking77-es-la`) | Traducción al español latinoamericano de BANKING77 (GPT-3.5-turbo + revisión manual parcial), publicada por `c2d-usp`. La ficha no da autores individuales | CC BY 4.0 | Frases en español; split test para el buscador y los tests |
| Multi3NLU++ (`uoe-nlp/multi3-nlu`) | Moghe, N., Razumovskaia, E., Guillou, L., Vulić, I., Korhonen, A. y Birch, A. (2023). *Multi3NLU++: A Multilingual, Multi-Intent, Multi-Domain Dataset for Natural Language Understanding in Task-Oriented Dialogue*. Findings of ACL 2023. Basado en NLU++ (Casanueva et al., 2022). La ficha dice «Citation: coming soon» y lista como contacto a Moghe, Razumovskaia y Guillou: **verifique la cita en el artículo** | CC BY 4.0 | Español, dominio banking: mapeo de intenciones y fuente de frases multi-intención |
| MInDS-14 (`PolyAI/minds14`) | Gerz, D., Su, P.-H., Kusztos, R., Mondal, A., Lis, M., Singhal, E., Mrkšić, N., Wen, T.-H. y Vulić, I. (2021). *Multilingual and Cross-Lingual Intent Detection from Spoken Data*. arXiv:2104.08524 | CC BY 4.0 | Opcional: solo transcripciones es-ES (sin audio) |

**Alineación BANKING77 es/en (verificada):** los splits tienen el mismo tamaño (10 003 / 3 080) y el mismo orden. La alineación se comprobó así:
- **Rótulos:** se asigna a cada variante de rótulo español la intención inglesa mayoritaria de sus filas. El 99,94 % de las filas coincide con esa mayoritaria, frente al 7,9 % con las filas permutadas al azar.
- **Similitud E5 entre lenguas:** el par alineado promedia 0,912 y un par al azar 0,801. El alineado gana en el 99,7 % de las filas.
- **Muestra manual:** 30 filas al azar (semilla 77) tienen el mismo significado, revisadas por Claude (`data/sources/alineacion_muestra30.csv`). Falta la revisión del equipo.

Con eso se escribió `data/raw/banking77_es_canonico.csv` (`split, idx, frase_es, text_en, intent, cambiado`, 13 083 filas).
Una frase española está rota: train/1683 es solo «*». Se conserva y la evaluación del buscador la excluye.

**Multi3NLU++ (español, banking):**
- 2 071 frases únicas en 20 folds disjuntos (100–109 por fold). No hay train/test oficiales: el corpus está pensado para validación cruzada.
- 48 intenciones.
- **1 438 frases (69 %) tienen 2 o más intenciones**: 639 tienen 2, 460 tienen 3, 255 tienen 4 y 84 tienen 5–6. Otras 88 no tienen intención.
- Copia local: `data/sources/multi3nlu_es_banking.jsonl`.

**MInDS-14 es-ES:**
- Se obtuvieron las transcripciones **sin descargar el audio**: el parquet de 39 MB se leyó por columnas con `HfFileSystem` y solo se transfirieron 127 KB.
- 486 grabaciones transcritas en 14 intenciones (`data/sources/minds14_es_transcripciones.csv`).

## Instalación

**Colab (T4):** abra el notebook, active GPU y ejecute en orden. No reinstale PyTorch.

**Laptop con RTX 4060 (8 GB):** requiere **Python >= 3.11** (transformers 5.24 lo exige). En Windows 11 se probó con Python 3.12.10 y `torch 2.11.0+cu128`.
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
# PyTorch con CUDA: use el comando que da https://pytorch.org/get-started/locally/ para su CUDA
pip install -r requirements.txt
python -c "import torch;print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```
En Windows, `bitsandbytes` 0.50 tiene soporte nativo; si falla al cargar en 4 bits, use WSL2 (Ubuntu) con el driver NVIDIA de Windows. Registre las versiones: `train_qlora.py` las guarda en `artifacts/runs/<run>/env.json`.

## Comandos

```bash
# Fuentes, ontología y buscador (corpus v2)
python src/fuentes_datos.py                            # licencias, BANKING77 es/en canónico, Multi3NLU++, MInDS-14 (texto)
python src/build_ontology.py                           # data/ontology/intents_map.csv y multi3nlu_map.csv
python src/retrieval.py build --revision 614241f622f53c4eeff9890bdc4f31cfecc418b3
python artifacts/evaluation/retrieval_intents_v2/evaluar_buscador.py   # dense k4/k6 y doc por intención (mismas 760 frases)
python src/build_revision_guias.py                     # regenera data/corpus/REVISION_GUIAS.md
python src/build_dataset_v2.py                         # selección del dataset v2 (sin respuestas) + retrieved_k6
python src/finalize_dataset_v2.py --validar lote_01     # valida un lote de respuestas; sin argumentos escribe data/raw/dataset_v2.jsonl
python src/build_robustez_v2.py                        # conjunto de robustez (20)
python src/export_revision_v2.py                       # hojas de revisión en data/review/

# Datos (históricos: el seed cita G05-v1, archivada)
python src/build_seed_dataset.py                       # borradores trazables -> data/raw/
python src/prepare_data.py --tokenizer Qwen/Qwen2.5-1.5B-Instruct --revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306
python src/prepare_data.py --only-reviewed             # cuando haya registros approved
python src/prepare_data.py --banking77-export          # consultas candidatas de BANKING77-es
python src/review.py export --input data/archive/raw/seed_academico_v1.jsonl --out data/raw/revision_seed_v1.csv

# Entrenamiento
python src/train_qlora.py --smoke                      # 5 pasos: memoria, pérdida, máscara
python src/train_qlora.py                              # ajuste completo (config YAML)
python src/train_qlora.py --resume                     # reanuda; aborta si cambiaron config o datos
python src/train_qlora.py --max-length 1024 --run-name v1_len1024   # si falta VRAM

# Recarga, RAG, evaluación y demo
python src/inference.py --adapter artifacts/adapter/qwen15b_qlora_ensayo_v1 --n 3
python src/retrieval.py build && python src/retrieval.py eval --split validation --k 4
python src/evaluate.py --adapter artifacts/adapter/qwen15b_qlora_ensayo_v1 --split test --evidence retrieved
python src/evaluate.py --adapter artifacts/adapter/qwen15b_qlora_ensayo_v1 --split test --evidence gold
python src/app.py --adapter artifacts/adapter/qwen15b_qlora_ensayo_v1

# Pruebas sin GPU
python tests/make_tiny_model.py && python tests/test_offline.py
```

## Qué produce un entrenamiento

`artifacts/runs/<run>/`: `env.json` (GPU, VRAM, versiones), `run_config.json` (config + huella de datos + revisión resuelta), `data_report.json` (tamaño, estado de revisión, ajustes de longitud), `mask_check.txt` (texto enmascarado vs. objetivo de un batch), `train_log.jsonl` (paso, pérdida, lr, memoria), `log_history.json`, `summary.json`, `reload_test.json` y checkpoints.
`artifacts/adapter/<run>/`: adaptador LoRA, tokenizer, `intentaug_base.json` (base y revisión) y `LEEME.md` con el ejemplo de carga.

## Decisiones de implementación

- **Formato:** sistema (rol + 8 reglas + evidencia con identificadores) → historial en orden → consulta → respuesta objetivo. Definido una sola vez en `src/common.py` y compartido por entrenamiento, evaluación y demo.
- **Pérdida solo sobre la respuesta:** se renderiza el chat template de Qwen con y sin respuesta y se enmascara por offsets de caracteres. Se entrena la respuesta y `<|im_end|>`; sistema, usuario, historial (incluidos turnos previos del asistente) y padding quedan en -100. Se prefirió a `assistant_only_loss` de TRL porque exige marcas `{% generation %}` que la plantilla de Qwen2.5 no trae. La prueba `test_mask_is_exactly_response` comprueba que el objetivo decodificado es exactamente la respuesta + `<|im_end|>`.
- **Trainer de Transformers** en lugar de `SFTTrainer`: control directo de la máscara y del collator, menos dependencia de cambios de API.
- **Política de longitud:** si un ejemplo excede `max_length`, se quitan primero los fragmentos no citados y luego los turnos más antiguos; nunca la respuesta ni la evidencia citada. Si aun así excede, se excluye y queda registrado.
- **Añadidos no especificados en el informe** (ajustables y registrados): scheduler coseno, warmup 5 %, `max_grad_norm` 0.3, `paged_adamw_8bit`, semilla de partición 2026 distinta de la de entrenamiento (42), un fragmento distractor por ejemplo para simular ruido de recuperación.
- **Comparación A/B:** un solo modelo cargado; A usa `disable_adapter()`. Misma evidencia guardada por entrada para ambas condiciones.

## Datos fuente: BANKING77-es (`c2d-usp/banking77-es-la`, CC BY 4.0)

`python src/prepare_data.py --banking77-export` escribe `data/raw/banking77_candidatos.csv` con **1 071 consultas candidatas** (no son ejemplos de entrenamiento: les falta contexto y respuesta revisada). El mapeo está en `B77_MAP`, dentro de `src/prepare_data.py`, con una intención canónica por fila (`intent_canonico`):

| Categoría IntentAug | Intención BANKING77 | Consultas (train/test) |
|---|---|---|
| tarjeta_retenida (G01) | card_swallowed | 101 (61/40) |
| retiro_sin_efectivo (G02) | wrong_amount_of_cash_received | 220 (180/40) |
| | pending_cash_withdrawal | 183 (143/40) |
| transferencia_pendiente (G03) | pending_transfer | 188 (148/40) |
| | transfer_not_received_by_recipient | 211 (171/40) |
| | transfer_timing | 168 (128/40) |

**Decisiones de alcance (28-11-2026):**
- **`transfer_timing` se incluye:** G03 documenta los plazos de las transferencias internas, interbancarias inmediatas y diferidas, así que estas consultas tienen una respuesta fundamentada en el corpus.
- **`declined_cash_withdrawal` se excluye:** un retiro rechazado no genera cargo ni deja de entregar efectivo ya descontado. G02 solo cubre retiros con cargo y sin entrega, o con entrega de un monto menor.
- También quedan fuera, por no estar cubiertas por G01–G03: `cash_withdrawal_not_recognised` (fraude), `cash_withdrawal_charge`, el tipo de cambio, las recargas, `cancel_transfer`, `declined_transfer`/`failed_transfer`, `transfer_fee` y `balance_not_updated_after_bank_transfer` (abono entrante).

**Limitaciones del dataset fuente:**
- **Rótulos traducidos automáticamente:** la ficha declara `rotulo` como un entero 0–76 con una tabla de 77 nombres. En los CSV del snapshot `11f2c4d0…`, en cambio, es texto con **706 variantes** (`tarjeta_tragada`, `tarjeta_tr tragada.`, `tarjeta_digerida`, restos en inglés como `declined_cash_withdrawal`…). Solo el 39 % de las filas usa exactamente un nombre de la tabla de la ficha. Por eso el mapeo usa patrones sobre el rótulo normalizado. Como control, cada intención mapeada tiene 40 consultas en test, igual que el original.
- **`cambiado`:** según la ficha, vale 1 si la traducción de GPT-3.5-turbo fue corregida en la revisión humana y 0 si se conservó sin cambios. Hay 1 405 filas con 1 de 13 083 (10,7 %): 1 173 en train y 232 en test. La ficha dice «aprox. 21 %» y que «13083 oraciones requirieron corrección», cifras que no cuadran con los datos. Además, menciona revisión «en portugués» (texto heredado de la versión PT). En consecuencia, el ~89 % de las frases es traducción automática sin corrección humana. La revisión del equipo debe vigilar los calcos (p. ej. montos en £, «Reino Unido») antes de adaptar consultas al contexto peruano.
- Según la ficha, también se conservaron los errores de etiqueta del BANKING77 original (Ying & Thomas, 2022).

## Limitaciones del dataset de ensayo

Las respuestas salen de plantillas que citan solo el corpus. Train, validación y prueba comparten estructura de respuesta, así que **las métricas sobre este test serán optimistas**. Sirve para verificar el pipeline. Para la sustentación:
1. Revisar y corregir los borradores (`review.py`), marcando `approved` con revisor.
2. Ampliar hacia 500/100/150 con consultas reales de BANKING77-es (CC BY 4.0, citar), respuestas redactadas o revisadas por el equipo, y conservar procedencia en `source_ids`.
3. Redactar el **test de forma independiente** (75 escenarios × 2 variantes, 15 por categoría), sin reutilizar plantillas de entrenamiento.
4. Con k=4 el recall de casos combinados queda limitado (necesitan 5 a 7 fragmentos); comparar k=4 y k=6 en validación.

## Test independiente v1 (borrador, **archivado el 28-11-2026**)

> Reemplazado por un test nuevo que cubrirá las 10 familias del corpus v2 (todavía no construido). Este test cita G05-v1 y solo
> cubre 5 categorías. Sus archivos están ahora en `data/archive/raw/`; las rutas de abajo son las originales.
> El procedimiento de revisión sigue valiendo para el test nuevo.

`python src/build_test_independiente.py` genera `data/raw/test_independiente_v1.jsonl`, `data/processed/test_independiente.jsonl`
(se evalúa con `--split test_independiente`) y `data/raw/test_independiente_v1_reporte.json`.

- **Fuente:** solo el split *test* de BANKING77-es (cada frase se coteja con el dataset en caché y con `banking77_candidatos.csv`).
  75 escenarios × 2 variantes = 150 registros; 15 escenarios por categoría. Una variante es la consulta real y la otra la redactó el equipo
  en el registro opuesto, con los mismos hechos e importes. Se adaptaron 8 consultas reales a Perú (£/$ → S/, Metro Bank en
  High St. Kensington → otro banco en Miraflores, Centro de Lima o la av. Arequipa); el original queda en `source_text`.
- **Combinados:** dos consultas reales de categorías distintas (6 TR+RS, 4 TR+TP, 5 RS+TP).
- **Ambigüedad/fuera de cobertura** (rótulos BANKING77): `tipo de cambio`/`tasa_de_cambio` (exchange_rate, 4), `recarga_automatica` (1),
  `límites_de_recarga` (1), `recargar_con_efectivo_o_cheque` (1), `topping_up_by_card` (2: una fuera de cobertura y una ambigua,
  «¿dónde está mi dinero?»), `cargo_por_transferencia` (transfer_fee, 2), `cargo_por_retiro_en_efectivo` (cash_withdrawal_charge, 2),
  `tarjeta_no_funciona` (card_not_working, 2, ambiguas).
- **Anotación:** respuestas de referencia con redacción propia (no las plantillas de `build_seed_dataset.py`) que citan solo el corpus;
  `contexts` = fragmentos gold + 1 distractor de otra guía; `step_checks` con patrones generales de contenido. Criterio de
  `expected_action`: preguntar solo si el dato faltante cambia el siguiente paso (orientar 66, orientar_y_aclarar 54, derivar 24, aclarar 6).
- **Verificado por el script:** 0 errores de esquema; 0 duplicados o casi duplicados (normalizados, similitud ≥ 0.85) contra train y
  validation ni dentro del test; ninguna consulta real reutilizada.
- **Advertencias:** 16 de 30 referencias combinadas superan 384 tokens (máx. 465). *Resuelto 28-11-2026:* `max_new_tokens` pasó a 512.
  *Resuelto 28-11-2026:* `prepare_data.py` ya excluye por defecto los registros del test independiente y todo `data/archive/`.

**Procedimiento de revisión** (`data/raw/revision_test_independiente_v1.csv`, una fila por registro):
1. **Dos revisores** revisan cada registro de forma independiente: consulta (natural, mismo hecho en ambas variantes, adaptación a Perú
   correcta frente a `source_text`), evidencia, respuesta de referencia y pasos requeridos.
2. Cada uno completa `decision` (`approved` / `rejected` / `in_review`) y **`reviewer` con su nombre**: `review.py import` rechaza un
   `approved` sin revisor. Los desacuerdos se resuelven en conjunto y se registran en `comentario`.
3. **Correcciones:** la respuesta corregida va en `respuesta_corregida` (el import verifica que solo cite fragmentos de `contexts`; la
   original queda en `expected_response_original`). Si cambian `step_checks`, `missing_fields`, `expected_action` o `gold_chunk_ids`,
   se anotan en `comentario` y se corrigen en `src/build_test_independiente.py`; luego se regenera y se vuelve a importar.
4. `python src/review.py import --input data/raw/test_independiente_v1.jsonl --csv data/raw/revision_test_independiente_v1.csv --out data/raw/test_independiente_v1_revisado.jsonl`
5. Solo con registros `approved` se evalúa, una única vez, el adaptador elegido. Ni el test independiente ni `test.jsonl` se usan para
   elegir hiperparámetros, checkpoint ni configuración de recuperación.

## Pendiente para la sustentación (8-12-2026)

- [x] Ejecutar `--smoke` en RTX 4060; `env.json`, logs y `reload_test.json` guardados (28-11-2026).
- [x] Ajuste completo en la RTX 4060 con datos `draft` (28-11-2026). Repetir con datos `approved`.
- [ ] `banking77_candidatos.csv` (1071 consultas en 6 intenciones): emparejar con guías y redactar respuestas revisadas.
- [ ] Revisión humana del corpus y del dataset; entrenamiento con datos `approved`.
- [x] Test independiente v1 generado como borrador (28-11-2026); archivado al pasar al corpus v2.
- [x] Corpus v2 (G05 v2, G06–G15), ontología de 77 intenciones y evaluación del buscador por intención (28-11-2026).
- [x] Propuestas del buscador decididas por el equipo y aplicadas (1, 2, 4, 5, 6, 8, 10 + G01/G02/G06), con nueva medición (28-11-2026).
- [ ] Revisar las guías con `data/corpus/REVISION_GUIAS.md`.
- [x] Selección del dataset v2 y particiones (`data/raw/dataset_v2_seleccion.jsonl`, 28-11-2026).
- [x] Respuestas v2 redactadas (Claude) y validadas automáticamente; particiones v2 y robustez regeneradas (28-11-2026).
- [ ] Revisión humana con `data/review/` (12-12-2026: importada la de José; faltan Marlon, Anabel y Alonso): test con doble revisión; **train y validation por muestreo** (100 y 30 filas, un revisor), robustez con un revisor. [ ] `prepare_data.py --only-reviewed`. [ ] Entrenamiento v3 (requiere autorización). [ ] Evaluación A/B en test y robustez con evidencia recuperada.
- [ ] Añadir al entrenamiento ejemplos con evidencia vacía o irrelevante (B inventa citas sin evidencia) y reforzar los combinados.
- [ ] Medir latencia, memoria pico y equidad formal/coloquial en el hardware final (12-12-2026: latencia de la demo medida con casos de control, NF4 y bf16 fusionado).
- [x] Buscador: política de historial, modo multi, anclas y ajuste de k (12-12-2026).
- [x] Casos de control de la demo y `run_control.py` (12-12-2026).
- [ ] Opcional: juez LLM documentado; comparación con Qwen 7B si el hardware lo permite.
