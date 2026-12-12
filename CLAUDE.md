# CLAUDE.md — IntentAug

Asistente de orientación bancaria para la fintech **ficticia** FinAndes Demo (curso ISIA-119, UPAO, Grupo 4).
Qwen/Qwen2.5-1.5B-Instruct (revisión `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`) + adaptador QLoRA
+ RAG con intfloat/multilingual-e5-small (`614241f6…`) y Chroma. **README.md tiene el estado real y las decisiones de diseño: léelo primero.**
`PROMPTS_PENDIENTES.md` (local, sin versionar) tiene los próximos pasos del equipo.

## Estado (12-12-2026, después del prompt 10B-hoy)
- Corpus revisado: **15 guías, 107 fragmentos**. Revisión de José (R2) y Marlon (R1) aplicada con las decisiones D1–D11
  (`data/corpus/revision_guias/Marlon.md`; registro en `aplicacion_10b.md`). 14 guías subieron de versión (G06 sigue en v2;
  G03, G04, G07, G08 y G09 en v2; las demás en v3). Las anteriores están en `data/archive/corpus/`; el remapeo de ids está en
  `revision_guias/remap_10b.json`.
- Dataset: 545 train / 108 validation / 150 test + 20 robustez. Revisión humana **parcial**:
  - test: 38 filas `approved` (dos revisores, José y Marlon; 7 resueltas por el líder), 74 `in_review` (un revisor) y 38
    `draft`. **Faltan 112 segundas revisiones: no evaluar en test hasta completarlas.**
  - train: 36 `approved`; validation: 9; robustez: 3. El resto, `draft`. **No describirlo como revisado.**
- Contextos de train/validation recuperados con `RECOMENDADA` (multi k=8 + anclas); 11 % con evidencia incompleta.
  Hashes de los datos congelados para el v3 final: `artifacts/evaluation/guias_10b/hashes_datos_corpus.sha256`.
- Adaptador final: `artifacts/adapter/qwen15b_qlora_v3_final` (`configs/train_qlora_v3_final.yaml`, mismos
  hiperparámetros que el v3). El v3 borrador queda como referencia. **El test NO se usó.**
- Buscador recomendado (predeterminado en app, evaluate y run_control): `retrieval.RECOMENDADA` = multi, k=8, historial
  «seguimiento», anclas (resueltas por guía y sección: G04 sección 2 y G05 sección 3).

## Estructura
- `src/common.py` — formato único de prompt (sistema + evidencia + historial + consulta), corpus, filtro de datos sensibles.
- Datos: `src/build_dataset_v2.py` → `src/finalize_dataset_v2.py` (lotes de `data/raw/respuestas_v2/`) → `data/raw/dataset_v2.jsonl`;
  `src/build_robustez_v2.py` → `data/raw/robustez_v2.jsonl`; `src/prepare_data.py` → `data/processed/` + `data/manifest.json`.
  **`dataset_v2.jsonl` ya lleva revisiones humanas**: `finalize_dataset_v2.py` se niega a sobrescribirlo (usa `--forzar` solo a sabiendas).
- Revisión: `src/review.py` (`import-parcial --revisores Jose,Marlon --lider Marlon`: el último revisor prevalece; traduce
  ids viejos de las hojas con `remap_*.json`), `src/propagar_revision.py` (10A), `src/aplicar_10b.py` (pasos del 10B),
  `src/versionar_guias_10b.py` (versiones de guías). Hojas en `data/review/` y `data/review/por_revisor/`.
- Entrenamiento: `src/train_qlora.py` + `configs/train_qlora_v3_final.yaml` (v1, v2 y v3 borrador en `configs/`).
- `src/inference.py` (carga NF4, `load_merged` para demo y comprobaciones, `generate_stream`) · `src/retrieval.py` (E5 + Chroma; modos dense,
  hybrid, doc, multi, multi_hybrid; política de historial; anclas) · `src/evaluate.py` (A/B; `--merged` solo para comprobaciones, la evaluación final es NF4) · `src/app.py` (Gradio, streaming)
- `src/run_control.py` + `data/control/casos_demo.jsonl` — 12 casos de control de la demo (no son test).
- `artifacts/runs/<run>/` logs · `artifacts/adapter/<run>/` adaptadores (pesos sin versionar) · `artifacts/evaluation/` mediciones.
- `tests/` — pruebas offline en CPU con un Qwen2 diminuto · `notebooks/` — flujo para Colab (no ejecutado).

## Entorno local (verificado por el usuario)
- Windows 11, PowerShell, VS Code. venv en `.venv` (Python 3.12.10): usar `.\.venv\Scripts\python.exe`.
- GPU RTX 4060 Laptop, 8 GB VRAM, capacidad 8.9 (BF16 sí).
- torch 2.11.0+cu128, transformers 5.24.1, peft 0.22.0, bitsandbytes 0.50.2, trl 1.19.0,
  datasets 5.2.0, chromadb 1.5.9, gradio 6.32.0.
- En caché HF (`%USERPROFILE%\.cache\huggingface\hub`): Qwen 1.5B (revisión fijada),
  multilingual-e5-small, dataset c2d-usp/banking77-es-la. Usar `HF_HUB_OFFLINE=1`.
- Tareas de GPU: una a la vez y con `PYTORCH_CUDA_ALLOC_CONF=per_process_memory_fraction:0.85,garbage_collection_threshold:0.7,max_split_size_mb:128`
  (sin eso, el asignador llegó a reservar 11.7 GB y colgó la laptop).
- transformers 5: `apply_chat_template(..., tokenize=True)` devuelve un dict; para contar tokens, renderizar con `tokenize=False` y tokenizar.
- Avisos ignorables en Windows: "triton not found", "Redirects are currently not supported".

## Comandos principales
```powershell
.\.venv\Scripts\python.exe src/prepare_data.py --tokenizer Qwen/Qwen2.5-1.5B-Instruct --revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306
.\.venv\Scripts\python.exe src/review.py import-parcial --revisores Jose,Marlon --lider Marlon   # valida; --escribir para aplicar
.\.venv\Scripts\python.exe src/aplicar_10b.py <paso>                                         # pasos del 10B (ver docstring)
.\.venv\Scripts\python.exe src/train_qlora.py --config configs/train_qlora_v3_final.yaml --smoke   # ensayo de 5 pasos
.\.venv\Scripts\python.exe src/retrieval.py build --revision 614241f622f53c4eeff9890bdc4f31cfecc418b3
.\.venv\Scripts\python.exe src/run_control.py --adapter artifacts/adapter/qwen15b_qlora_v3_final
.\.venv\Scripts\python.exe src/app.py --adapter artifacts/adapter/qwen15b_qlora_v3_final --merged
.\.venv\Scripts\python.exe tests/make_tiny_model.py; .\.venv\Scripts\python.exe tests/test_offline.py --skip=test_splits_no_leak_and_citations
```

## Reglas de trabajo
- No ejecutar el entrenamiento completo (sin `--smoke`) sin autorización explícita.
- No cambiar hiperparámetros, la revisión del modelo ni el formato de datos sin preguntar.
  Si falta memoria: proponer primero `--max-length`, luego acumulación, y esperar confirmación.
- **No usar `data/processed/test.jsonl` para decidir nada** (configuración, checkpoint, buscador). La evaluación final en test
  se hace una sola vez y con `retrieval.RECOMENDADA`. La prueba `test_splits_no_leak_and_citations` lee el test: omitirla con `--skip`.
- Si un comando falla: mostrar el error, diagnosticar y proponer la corrección mínima antes de aplicarla.
  En problemas de API de librería, verificar la firma instalada (`inspect`) en vez de suponerla.
- No borrar `artifacts/` ni `data/` sin preguntar. Lo retirado va a `data/archive/` o `artifacts/archive/`.
- Regla de versiones de las guías: si cambia el texto, sube de versión y la anterior va a `data/archive/corpus/`.
- Distinguir siempre lo ejecutado (con salida real) de lo solo escrito.
- Git: trabajar en `main`; no incluir archivos locales de otros (p. ej. `data/corpus/revision_guias/Marlon.md`,
  `PROMPTS_PENDIENTES.md`) ni pesos (`*.safetensors`, checkpoints).
