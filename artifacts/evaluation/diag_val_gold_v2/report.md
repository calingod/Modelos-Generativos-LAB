# Evaluación diag_val_gold_v2

- Split: validation (20 entradas) | evidencia: gold (k=4)
- Base: Qwen/Qwen2.5-1.5B-Instruct @ 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 | adaptador: artifacts/adapter/qwen15b_qlora_ensayo_v2
- Recall de recuperación: {'media': 1.0, 'ic95': [1.0, 1.0], 'n': 20, 'n_escenarios': 10}

| Métrica | B |
|---|---|
| adecuacion_auto | 0.65 [0.35, 0.9] |
| cobertura_pasos | 0.8648 [0.7481, 0.9714] |
| citas_validas | 1.0 [1.0, 1.0] |
| tiene_cita | 1.0 [1.0, 1.0] |
| aclaracion_ok | 0.9 [0.7, 1.0] |
| pregunta_innecesaria | 0.5 [0.1, 0.9] |
| importes_conservados | 0.9286 [0.7857, 1.0] |
| deriva_asesor | — |
| accion_falsa | 0.0 [0.0, 0.0] |
| ttft_s | 0.389 |
| total_s | 48.975 |
| new_tokens | 191.15 |
| peak_mem_mb | 1282.51 |

Equidad B: {'formal': 0.7, 'coloquial': 0.6, 'diferencia_formal_menos_coloquial': 0.1}

Métricas automáticas heurísticas (expresiones regulares sobre texto normalizado). Fidelidad y respaldo de
citas se completan con la revisión ciega de dos revisores (revision_ciega.csv).