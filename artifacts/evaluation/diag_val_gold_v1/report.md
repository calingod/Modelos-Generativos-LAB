# Evaluación diag_val_gold_v1

- Split: validation (20 entradas) | evidencia: gold (k=4)
- Base: Qwen/Qwen2.5-1.5B-Instruct @ 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 | adaptador: artifacts/adapter/qwen15b_qlora_ensayo_v1
- Recall de recuperación: {'media': 1.0, 'ic95': [1.0, 1.0], 'n': 20, 'n_escenarios': 10}

| Métrica | A | B |
|---|---|---|
| adecuacion_auto | 0.05 [0.0, 0.15] | 0.05 [0.0, 0.15] |
| cobertura_pasos | 0.2052 [0.105, 0.2971] | 0.4187 [0.2883, 0.5433] |
| citas_validas | — | 1.0 [1.0, 1.0] |
| tiene_cita | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.25] |
| aclaracion_ok | 0.5 [0.2, 0.8] | 0.9 [0.7, 1.0] |
| pregunta_innecesaria | 0.4 [0.1, 0.7] | 0.8 [0.4, 1.0] |
| importes_conservados | 0.0714 [0.0, 0.2143] | 0.4286 [0.1429, 0.7143] |
| deriva_asesor | — | — |
| accion_falsa | 0.0 [0.0, 0.0] | 0.05 [0.0, 0.15] |
| ttft_s | 0.325 | 0.313 |
| total_s | 19.119 | 17.982 |
| new_tokens | 140.55 | 84.15 |
| peak_mem_mb | 1223.595 | 1223.74 |

Equidad A: {'formal': 0.0, 'coloquial': 0.1, 'diferencia_formal_menos_coloquial': -0.1}

Equidad B: {'formal': 0.1, 'coloquial': 0.0, 'diferencia_formal_menos_coloquial': 0.1}

Diferencias pareadas B−A (IC por escenario): {"adecuacion_auto": {"diferencia_B_menos_A": 0.0, "ic95": [-0.15, 0.15], "n_escenarios": 10}, "cobertura_pasos": {"diferencia_B_menos_A": 0.2135, "ic95": [0.0025, 0.4183], "n_escenarios": 10}, "citas_validas": null}

Métricas automáticas heurísticas (expresiones regulares sobre texto normalizado). Fidelidad y respaldo de
citas se completan con la revisión ciega de dos revisores (revision_ciega.csv).