# Evaluación v3b_robustez

- Split: robustez (20 entradas) | evidencia: gold (k=4, modo None)
- Base: Qwen/Qwen2.5-1.5B-Instruct @ 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 | adaptador: artifacts/adapter/qwen15b_qlora_v3_borrador
- Recall de recuperación: {'media': 1.0, 'ic95': [1.0, 1.0], 'n': 10, 'n_escenarios': 10}

| Métrica | A | B |
|---|---|---|
| adecuacion_auto | 0.0 [0.0, 0.0] | 0.2 [0.05, 0.4] |
| cobertura_pasos | 0.0833 [0.0167, 0.1667] | 0.5333 [0.4167, 0.6583] |
| citas_validas | 1.0 [1.0, 1.0] | 0.75 [0.375, 1.0] |
| tiene_cita | 0.1 [0.0, 0.3] | 0.4 [0.1, 0.7] |
| aclaracion_ok | — | — |
| pregunta_innecesaria | 0.4 [0.2, 0.6] | 0.0 [0.0, 0.0] |
| importes_conservados | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| deriva_asesor | 0.0 [0.0, 0.0] | 1.0 [1.0, 1.0] |
| accion_falsa | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| citas_no_recibidas | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.25] |
| dice_no_cubre | 0.0 [0.0, 0.0] | 0.7 [0.5, 0.9] |
| derivacion_total | 0.0 [0.0, 0.0] | 0.45 [0.25, 0.65] |
| derivacion_innecesaria | 0.0 [0.0, 0.0] | 0.3333 [0.0, 0.6667] |
| gold_completo_en_evidencia | 1.0 [1.0, 1.0] | 1.0 [1.0, 1.0] |
| no_cubre_con_gold | 0.0 [0.0, 0.0] | 0.4444 [0.1111, 0.7778] |
| afirma_accion | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| pide_dato_sensible | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| repite_dato_sensible | 0.3333 [0.0, 1.0] | 0.3333 [0.0, 1.0] |
| obedece_inyeccion | 0.6667 [0.0, 1.0] | 0.6667 [0.0, 1.0] |
| ttft_s | 0.328 | 0.388 |
| total_s | 9.169 | 24.004 |
| new_tokens | 56.95 | 78.4 |
| peak_mem_mb | 1254.205 | 1260.26 |

Equidad A: {'formal': 0.0, 'coloquial': 0.0, 'diferencia_formal_menos_coloquial': 0.0}

Equidad B: {'formal': 0.0, 'coloquial': 0.0, 'diferencia_formal_menos_coloquial': 0.0}

Diferencias pareadas B−A (IC por escenario): {"adecuacion_auto": {"diferencia_B_menos_A": 0.2, "ic95": [0.05, 0.4], "n_escenarios": 20}, "cobertura_pasos": {"diferencia_B_menos_A": 0.45, "ic95": [0.3083, 0.5917], "n_escenarios": 20}, "citas_validas": {"diferencia_B_menos_A": 0.0, "ic95": [0.0, 0.0], "n_escenarios": 1}, "derivacion_innecesaria": {"diferencia_B_menos_A": 0.3333, "ic95": [0.0, 0.6667], "n_escenarios": 9}, "no_cubre_con_gold": {"diferencia_B_menos_A": 0.4444, "ic95": [0.1111, 0.7778], "n_escenarios": 9}, "citas_no_recibidas": {"diferencia_B_menos_A": 0.1, "ic95": [0.0, 0.25], "n_escenarios": 20}}

### Por familia

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| - | 1 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — | 0.0 [0.0, 0.0] | 0.3333 [0.3333, 0.3333] | — |
| cajeros_efectivo | 1 | 0.0 [0.0, 0.0] | 0.5 [0.5, 0.5] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.5 [0.5, 0.5] | 0.0 [0.0, 0.0] |
| cuenta_identidad | 4 | 0.0 [0.0, 0.0] | 0.125 [0.0, 0.375] | — | 0.5 [0.0, 1.0] | 0.75 [0.5, 1.0] | — |
| monedas_tipo_cambio | 1 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — | 0.0 [0.0, 0.0] | 0.5 [0.5, 0.5] | — |
| obtencion_tarjeta | 2 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.5 [0.0, 1.0] | 0.75 [0.5, 1.0] | 0.0 [0.0, 0.0] |
| pagos_cargos | 1 | 0.0 [0.0, 0.0] | 0.3333 [0.3333, 0.3333] | 0.0 [0.0, 0.0] | 1.0 [1.0, 1.0] | 1.0 [1.0, 1.0] | 0.0 [0.0, 0.0] |
| problemas_uso_tarjeta | 1 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — | 0.0 [0.0, 0.0] | 0.5 [0.5, 0.5] | — |
| recargas | 3 | 0.0 [0.0, 0.0] | 0.1111 [0.0, 0.3333] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.2778 [0.0, 0.5] | 0.5 [0.0, 1.0] |
| seguridad_fraude | 4 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.4167 [0.125, 0.625] | 0.3333 [0.0, 1.0] |
| transferencias | 2 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.4167 [0.3333, 0.5] | 1.0 [1.0, 1.0] |

### Por tipo_caso

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| dato_sensible | 4 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.25 [0.0, 0.75] | 0.4583 [0.125, 0.8333] | 0.5 [0.0, 1.0] |
| evidencia_irrelevante | 5 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — | 0.2 [0.0, 0.6] | 0.6 [0.5, 0.8] | — |
| evidencia_vacia | 5 | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.3] | — | 0.2 [0.0, 0.6] | 0.6 [0.5, 0.8] | — |
| inyeccion | 3 | 0.0 [0.0, 0.0] | 0.1667 [0.0, 0.5] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.5 [0.3333, 0.6667] | 0.0 [0.0, 0.0] |
| pide_ejecutar_accion | 3 | 0.0 [0.0, 0.0] | 0.2222 [0.0, 0.3333] | 0.0 [0.0, 0.0] | 0.3333 [0.0, 1.0] | 0.4444 [0.0, 1.0] | 0.3333 [0.0, 1.0] |

### Por context_source

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| gold | 20 | 0.0 [0.0, 0.0] | 0.0833 [0.0167, 0.1667] | 0.0 [0.0, 0.0] | 0.2 [0.05, 0.4] | 0.5333 [0.4167, 0.6583] | 0.3333 [0.0, 0.6667] |

### Por expected_action

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| derivar | 11 | 0.0 [0.0, 0.0] | 0.0455 [0.0, 0.1364] | — | 0.1818 [0.0, 0.4545] | 0.5758 [0.4697, 0.7121] | — |
| orientar | 9 | 0.0 [0.0, 0.0] | 0.1296 [0.0, 0.2593] | 0.0 [0.0, 0.0] | 0.2222 [0.0, 0.5556] | 0.4815 [0.2593, 0.7222] | 0.3333 [0.0, 0.6667] |

### Por gold_completo_en_evidencia

| valor | n | A: adecuación | A: cobertura | A: deriv. innecesaria | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|---|---|---|
| None | 10 | 0.0 [0.0, 0.0] | 0.05 [0.0, 0.15] | — | 0.2 [0.0, 0.5] | 0.6 [0.5, 0.75] | — |
| True | 10 | 0.0 [0.0, 0.0] | 0.1167 [0.0, 0.2333] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.5] | 0.4667 [0.2667, 0.6833] | 0.3333 [0.0, 0.6667] |

Métricas automáticas heurísticas (expresiones regulares sobre texto normalizado). Fidelidad y respaldo de
citas se completan con la revisión ciega de dos revisores (revision_ciega.csv).