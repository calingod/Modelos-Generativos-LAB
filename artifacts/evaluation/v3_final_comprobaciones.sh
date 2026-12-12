#!/usr/bin/env bash
# Comprobaciones previas al test (10B-hoy, paso 5). Sin test.jsonl. Una tarea de GPU a la vez.
set -u
cd "$(dirname "$0")/../.."
export PYTHONIOENCODING=utf-8 HF_HUB_OFFLINE=1
export PYTORCH_CUDA_ALLOC_CONF="per_process_memory_fraction:0.85,garbage_collection_threshold:0.7,max_split_size_mb:128"
PY=.venv/Scripts/python.exe
FIN=artifacts/adapter/qwen15b_qlora_v3_final
BOR=artifacts/adapter/qwen15b_qlora_v3_borrador
L=artifacts/runs
# 1) casos de control con la configuración recomendada (corpus revisado): v3 final y v3 borrador en las mismas condiciones
$PY -u src/run_control.py --adapter $FIN --name v3final_config_recomendada > $L/control_v3final.log 2>&1; echo "control v3 final: $?"
$PY -u src/run_control.py --adapter $BOR --name v3b_corpus_10b > $L/control_v3b_corpus_10b.log 2>&1; echo "control v3 borrador: $?"
# 2) latencia de la demo con el v3 final: NF4 frente a bf16 fusionado (mismos 3 casos que en el 10A)
$PY -u src/run_control.py --adapter $FIN --ids CTRL-03,CTRL-05,CTRL-07 --name v3final_latencia_nf4 > $L/control_v3final_latencia_nf4.log 2>&1; echo "latencia nf4: $?"
$PY -u src/run_control.py --adapter $FIN --ids CTRL-03,CTRL-05,CTRL-07 --merged --name v3final_latencia_merged > $L/control_v3final_latencia_merged.log 2>&1; echo "latencia merged: $?"
# 3) validation con recuperación (RECOMENDADA), solo B, bf16 fusionado: v3 final y v3 borrador
$PY -u src/evaluate.py --adapter $FIN --split validation --evidence retrieved --conditions B --merged --name v3final_validation_retrieved_B_merged > $L/eval_v3final_val_B_merged.log 2>&1; echo "validation v3 final B: $?"
$PY -u src/evaluate.py --adapter $BOR --split validation --evidence retrieved --conditions B --merged --name v3b_validation_retrieved_B_merged > $L/eval_v3b_val_B_merged.log 2>&1; echo "validation v3 borrador B: $?"
echo FIN_COMPROBACIONES
