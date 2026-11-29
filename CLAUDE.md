# CLAUDE.md — IntentAug

Asistente de orientación bancaria para la fintech **ficticia** FinAndes Demo (curso ISIA-119, UPAO, Grupo 4).
Qwen/Qwen2.5-1.5B-Instruct (revisión `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`) + adaptador QLoRA
+ RAG con intfloat/multilingual-e5-small y Chroma. **README.md tiene el estado real y las decisiones de diseño: léelo primero.**

## Estructura
- `src/common.py` — formato único de prompt (sistema + evidencia + historial + consulta), corpus, utilidades.
- `src/build_seed_dataset.py` → `data/raw/` · `src/prepare_data.py` → `data/processed/` + `data/manifest.json`
- `src/review.py` — revisión humana por CSV · `src/train_qlora.py` + `configs/train_qlora.yaml` — QLoRA
- `src/inference.py` (recarga) · `src/retrieval.py` (Chroma+E5) · `src/evaluate.py` (A/B) · `src/app.py` (Gradio)
- `data/corpus/` — 5 guías ficticias · `artifacts/runs/<run>/` logs · `artifacts/adapter/<run>/` adaptadores
- `tests/` — pruebas offline en CPU con un Qwen2 diminuto · `notebooks/` — flujo para Colab

## Entorno local (verificado por el usuario)
- Windows 11, PowerShell, VS Code. venv en `.venv` (Python 3.12.10): usar `.\.venv\Scripts\python.exe`.
- GPU RTX 4060 Laptop, 8 GB VRAM, capacidad 8.9 (BF16 sí).
- torch 2.11.0+cu128, transformers 5.24.1, peft 0.22.0, bitsandbytes 0.50.2, trl 1.19.0,
  datasets 5.2.0, chromadb 1.5.9, gradio 6.32.0.
- En caché HF (`C:\Users\Marlon\.cache\huggingface\hub`): Qwen 1.5B (revisión fijada),
  multilingual-e5-small, dataset c2d-usp/banking77-es-la.
- Avisos ignorables en Windows: "triton not found", "Redirects are currently not supported".

## Comandos principales
```powershell
.\.venv\Scripts\python.exe src/prepare_data.py --tokenizer Qwen/Qwen2.5-1.5B-Instruct --revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306
.\.venv\Scripts\python.exe src/prepare_data.py --banking77-export
.\.venv\Scripts\python.exe src/train_qlora.py --smoke        # ensayo de 5 pasos
.\.venv\Scripts\python.exe src/train_qlora.py                # ajuste completo (solo con autorización)
.\.venv\Scripts\python.exe src/inference.py --adapter artifacts/adapter/<run> --n 3
.\.venv\Scripts\python.exe src/retrieval.py build
.\.venv\Scripts\python.exe tests/make_tiny_model.py; .\.venv\Scripts\python.exe tests/test_offline.py
```

## Reglas de trabajo
- No ejecutar el entrenamiento completo (sin `--smoke`) sin autorización explícita.
- No cambiar hiperparámetros, la revisión del modelo ni el formato de datos sin preguntar.
  Si falta memoria: proponer primero `--max-length`, luego acumulación, y esperar confirmación.
- Si un comando falla: mostrar el error, diagnosticar y proponer la corrección mínima antes de aplicarla.
  En problemas de API de librería, verificar la firma instalada (`inspect`) en vez de suponerla.
- No borrar `artifacts/` ni `data/` sin preguntar.
- Distinguir siempre lo ejecutado (con salida real) de lo solo escrito.
- El dataset actual es de ensayo: 150 registros `draft`. No describirlo como revisado.
