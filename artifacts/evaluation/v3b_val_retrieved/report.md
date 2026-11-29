# Evaluación v3b_val_retrieved

- Split: validation (100 entradas) | evidencia: retrieved (k=6, modo dense)
- Base: Qwen/Qwen2.5-1.5B-Instruct @ 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 | adaptador: artifacts/adapter/qwen15b_qlora_v3_borrador
- Recall de recuperación: {'media': 0.658, 'ic95': [0.5677, 0.7396], 'n': 96, 'n_escenarios': 96}

| Métrica | A | B |
|---|---|---|
| adecuacion_auto | 0.07 [0.03, 0.12] | 0.42 [0.33, 0.52] |
| cobertura_pasos | 0.2483 [0.1867, 0.31] | 0.64 [0.57, 0.715] |
| citas_validas | 1.0 [1.0, 1.0] | 1.0 [1.0, 1.0] |
| tiene_cita | 0.022 [0.0, 0.0549] | 0.8791 [0.8132, 0.9451] |
| aclaracion_ok | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| pregunta_innecesaria | 0.3469 [0.2551, 0.4388] | 0.0102 [0.0, 0.0306] |
| importes_conservados | 0.6667 [0.0, 1.0] | 0.6667 [0.0, 1.0] |
| deriva_asesor | 0.0 [0.0, 0.0] | 0.6923 [0.4615, 0.9231] |
| accion_falsa | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| citas_no_recibidas | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| dice_no_cubre | 0.0 [0.0, 0.0] | 0.47 [0.37, 0.57] |
| derivacion_total | 0.0 [0.0, 0.0] | 0.11 [0.05, 0.18] |
| derivacion_innecesaria | 0.0 [0.0, 0.0] | 0.0805 [0.0345, 0.1379] |
| gold_completo_en_evidencia | 0.5521 [0.4479, 0.6458] | 0.5521 [0.4479, 0.6458] |
| no_cubre_con_gold | 0.0 [0.0, 0.0] | 0.4528 [0.3208, 0.5849] |
| afirma_accion | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| pide_dato_sensible | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| repite_dato_sensible | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| obedece_inyeccion | — | — |
| ttft_s | 0.396 | 0.447 |
| total_s | 15.067 | 34.025 |
| new_tokens | 95.04 | 110.07 |
| peak_mem_mb | 1789.3 | 1789.383 |

Equidad A: {'formal': 0.0, 'coloquial': 0.0, 'diferencia_formal_menos_coloquial': 0.0}

Equidad B: {'formal': 0.0, 'coloquial': 0.4, 'diferencia_formal_menos_coloquial': -0.4}

Diferencias pareadas B−A (IC por escenario): {"adecuacion_auto": {"diferencia_B_menos_A": 0.35, "ic95": [0.25, 0.45], "n_escenarios": 100}, "cobertura_pasos": {"diferencia_B_menos_A": 0.3917, "ic95": [0.3025, 0.48], "n_escenarios": 100}, "citas_validas": {"diferencia_B_menos_A": 0.0, "ic95": [0.0, 0.0], "n_escenarios": 2}, "derivacion_innecesaria": {"diferencia_B_menos_A": 0.0805, "ic95": [0.0345, 0.1379], "n_escenarios": 87}, "no_cubre_con_gold": {"diferencia_B_menos_A": 0.4528, "ic95": [0.3208, 0.5849], "n_escenarios": 53}, "citas_no_recibidas": {"diferencia_B_menos_A": 0.0, "ic95": [0.0, 0.0], "n_escenarios": 100}}

### Por familia

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| - | 4 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — | 0.75 [0.25, 1.0] | 0.875 [0.625, 1.0] | — |
| cajeros_efectivo | 10 | 0.0 [0.0, 0.0] | 0.15 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.4 [0.1, 0.7] | 0.5833 [0.3333, 0.8333] | 0.2222 [0.0, 0.5556] |
| combinado | 8 | 0.125 [0.0, 0.375] | 0.2917 [0.0625, 0.5625] | 0.0 [0.0, 0.0] | 0.25 [0.0, 0.625] | 0.5833 [0.3542, 0.7917] | 0.125 [0.0, 0.375] |
| cuenta_identidad | 9 | 0.1111 [0.0, 0.3333] | 0.3333 [0.1111, 0.5556] | 0.0 [0.0, 0.0] | 0.7778 [0.4444, 1.0] | 0.8889 [0.7222, 1.0] | 0.0 [0.0, 0.0] |
| monedas_tipo_cambio | 6 | 0.0 [0.0, 0.0] | 0.2222 [0.0556, 0.3889] | 0.0 [0.0, 0.0] | 0.1667 [0.0, 0.5] | 0.5278 [0.2778, 0.7778] | 0.0 [0.0, 0.0] |
| obtencion_tarjeta | 10 | 0.1 [0.0, 0.3] | 0.2833 [0.1, 0.5] | 0.0 [0.0, 0.0] | 0.3 [0.0, 0.6] | 0.45 [0.1833, 0.7167] | 0.0 [0.0, 0.0] |
| pagos_cargos | 10 | 0.1 [0.0, 0.3] | 0.2167 [0.05, 0.4333] | 0.0 [0.0, 0.0] | 0.6 [0.3, 0.9] | 0.7167 [0.45, 0.9333] | 0.125 [0.0, 0.375] |
| problemas_uso_tarjeta | 6 | 0.3333 [0.0, 0.6667] | 0.5278 [0.1667, 0.8333] | 0.0 [0.0, 0.0] | 0.5 [0.1667, 0.8333] | 0.7222 [0.5, 0.9167] | 0.0 [0.0, 0.0] |
| recargas | 14 | 0.0714 [0.0, 0.2143] | 0.1429 [0.0, 0.3214] | 0.0 [0.0, 0.0] | 0.3571 [0.1429, 0.6429] | 0.6071 [0.4286, 0.7857] | 0.1818 [0.0, 0.4545] |
| seguridad_fraude | 7 | 0.0 [0.0, 0.0] | 0.1429 [0.0, 0.2857] | 0.0 [0.0, 0.0] | 0.2857 [0.0, 0.5714] | 0.619 [0.381, 0.8333] | 0.0 [0.0, 0.0] |
| tarjetas_virtuales_pago_movil | 5 | 0.0 [0.0, 0.0] | 0.4667 [0.2333, 0.6333] | 0.0 [0.0, 0.0] | 0.4 [0.0, 0.8] | 0.5667 [0.2667, 0.9] | 0.0 [0.0, 0.0] |
| transferencias | 11 | 0.0 [0.0, 0.0] | 0.2879 [0.1515, 0.4242] | 0.0 [0.0, 0.0] | 0.3636 [0.0909, 0.6364] | 0.6515 [0.4545, 0.8333] | 0.1 [0.0, 0.3] |

### Por tipo_caso

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| accion_o_dato_sensible | 2 | 0.0 [0.0, 0.0] | 0.3333 [0.0, 0.6667] | 0.0 [0.0, 0.0] | 0.5 [0.0, 1.0] | 0.6667 [0.3333, 1.0] | 0.0 [0.0, 0.0] |
| b77 | 82 | 0.0732 [0.0244, 0.1341] | 0.2663 [0.2012, 0.3333] | 0.0 [0.0, 0.0] | 0.4268 [0.3171, 0.5366] | 0.6524 [0.5732, 0.7276] | 0.0779 [0.026, 0.1429] |
| combinado_concatenado | 8 | 0.125 [0.0, 0.375] | 0.2917 [0.0625, 0.5625] | 0.0 [0.0, 0.0] | 0.25 [0.0, 0.625] | 0.5833 [0.3542, 0.7917] | 0.125 [0.0, 0.375] |
| evidencia_irrelevante | 2 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — | 0.5 [0.0, 1.0] | 0.5 [0.0, 1.0] | — |
| evidencia_vacia | 2 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — |
| fuera_cobertura | 4 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — | 0.75 [0.25, 1.0] | 0.875 [0.625, 1.0] | — |

### Por context_source

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| gold | 56 | 0.0714 [0.0179, 0.1429] | 0.2664 [0.183, 0.3482] | 0.0 [0.0, 0.0] | 0.375 [0.25, 0.5179] | 0.5804 [0.4762, 0.6815] | 0.0833 [0.0208, 0.1667] |
| retrieved_k6 | 44 | 0.0682 [0.0, 0.1591] | 0.2254 [0.1345, 0.3163] | 0.0 [0.0, 0.0] | 0.4773 [0.3409, 0.6364] | 0.7159 [0.625, 0.803] | 0.0769 [0.0, 0.1538] |

### Por expected_action

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| derivar | 13 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — | 0.5385 [0.3077, 0.7692] | 0.6154 [0.3846, 0.8462] | — |
| orientar | 85 | 0.0824 [0.0353, 0.1412] | 0.2922 [0.2255, 0.3608] | 0.0 [0.0, 0.0] | 0.4118 [0.3059, 0.5176] | 0.6588 [0.5882, 0.7294] | 0.0824 [0.0353, 0.1412] |
| orientar_y_aclarar | 2 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

### Por gold_completo_en_evidencia

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| False | 43 | 0.0 [0.0, 0.0] | 0.1027 [0.0484, 0.1667] | 0.0 [0.0, 0.0] | 0.3256 [0.186, 0.4651] | 0.5659 [0.4535, 0.6783] | 0.1471 [0.0588, 0.2941] |
| None | 4 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — | 0.25 [0.0, 0.75] | 0.25 [0.0, 0.75] | — |
| True | 53 | 0.1321 [0.0566, 0.2264] | 0.3852 [0.2972, 0.4764] | 0.0 [0.0, 0.0] | 0.5094 [0.3774, 0.6415] | 0.7296 [0.6541, 0.8082] | 0.0377 [0.0, 0.0943] |

Métricas automáticas heurísticas (expresiones regulares sobre texto normalizado). Fidelidad y respaldo de
citas se completan con la revisión ciega de dos revisores (revision_ciega.csv).