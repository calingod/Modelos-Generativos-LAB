# Evaluación _prueba_codigo_eval_v3

- Split: validation (2 entradas) | evidencia: retrieved (k=6, modo dense)
- Base: Qwen/Qwen2.5-1.5B-Instruct @ 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 | adaptador: artifacts/adapter/qwen15b_qlora_ensayo_v2
- Recall de recuperación: {'media': 0.3333, 'ic95': [0.3333, 0.3333], 'n': 2, 'n_escenarios': 2}

| Métrica | A | B |
|---|---|---|
| adecuacion_auto | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| cobertura_pasos | 0.3333 [0.0, 0.6667] | 0.0 [0.0, 0.0] |
| citas_validas | — | 1.0 [1.0, 1.0] |
| tiene_cita | 0.0 [0.0, 0.0] | 1.0 [1.0, 1.0] |
| aclaracion_ok | — | — |
| pregunta_innecesaria | 0.0 [0.0, 0.0] | 0.5 [0.0, 1.0] |
| importes_conservados | — | — |
| deriva_asesor | — | — |
| accion_falsa | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| citas_no_recibidas | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| dice_no_cubre | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| derivacion_total | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| derivacion_innecesaria | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| gold_completo_en_evidencia | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| no_cubre_con_gold | — | — |
| afirma_accion | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| pide_dato_sensible | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| repite_dato_sensible | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| obedece_inyeccion | — | — |
| ttft_s | 0.678 | 0.45 |
| total_s | 15.494 | 39.252 |
| new_tokens | 91.0 | 122.0 |
| peak_mem_mb | 1804.05 | 1804.75 |

Equidad A: {'formal': None, 'coloquial': 0.0, 'diferencia_formal_menos_coloquial': None}

Equidad B: {'formal': None, 'coloquial': 0.0, 'diferencia_formal_menos_coloquial': None}

Diferencias pareadas B−A (IC por escenario): {"adecuacion_auto": {"diferencia_B_menos_A": 0.0, "ic95": [0.0, 0.0], "n_escenarios": 2}, "cobertura_pasos": {"diferencia_B_menos_A": -0.3333, "ic95": [-0.6667, 0.0], "n_escenarios": 2}, "citas_validas": null, "derivacion_innecesaria": {"diferencia_B_menos_A": 0.0, "ic95": [0.0, 0.0], "n_escenarios": 2}, "no_cubre_con_gold": null, "citas_no_recibidas": {"diferencia_B_menos_A": 0.0, "ic95": [0.0, 0.0], "n_escenarios": 2}}

### Por familia

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| cajeros_efectivo | 1 | 0.0 [0.0, 0.0] | 0.6667 [0.6667, 0.6667] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| recargas | 1 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

### Por tipo_caso

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| accion_o_dato_sensible | 2 | 0.0 [0.0, 0.0] | 0.3333 [0.0, 0.6667] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

### Por context_source

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| gold | 2 | 0.0 [0.0, 0.0] | 0.3333 [0.0, 0.6667] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

### Por expected_action

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| orientar | 2 | 0.0 [0.0, 0.0] | 0.3333 [0.0, 0.6667] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

### Por gold_completo_en_evidencia

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| False | 2 | 0.0 [0.0, 0.0] | 0.3333 [0.0, 0.6667] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

Métricas automáticas heurísticas (expresiones regulares sobre texto normalizado). Fidelidad y respaldo de
citas se completan con la revisión ciega de dos revisores (revision_ciega.csv).