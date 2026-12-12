# Evaluación v3final_validation_retrieved_B_merged

- Split: validation (108 entradas) | evidencia: retrieved (k=8, modo multi)
- Base: Qwen/Qwen2.5-1.5B-Instruct @ 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 | adaptador: artifacts/adapter/qwen15b_qlora_v3_final
- Recall de recuperación: {'media': 0.6905, 'ic95': [0.6112, 0.7625], 'n': 104, 'n_escenarios': 104}

| Métrica | B |
|---|---|
| adecuacion_auto | 0.3519 [0.2593, 0.4444] |
| cobertura_pasos | 0.5784 [0.5065, 0.6485] |
| citas_validas | 1.0 [1.0, 1.0] |
| tiene_cita | 0.9709 [0.932, 1.0] |
| aclaracion_ok | 0.2727 [0.0, 0.5455] |
| pregunta_innecesaria | 0.0825 [0.0309, 0.1443] |
| importes_conservados | 0.0 [0.0, 0.0] |
| deriva_asesor | 0.5 [0.2, 0.8] |
| accion_falsa | 0.0 [0.0, 0.0] |
| citas_no_recibidas | 0.0 [0.0, 0.0] |
| dice_no_cubre | 0.1667 [0.1019, 0.2407] |
| derivacion_total | 0.0185 [0.0, 0.0463] |
| derivacion_innecesaria | 0.0102 [0.0, 0.0306] |
| gold_completo_en_evidencia | 0.5673 [0.4712, 0.6635] |
| no_cubre_con_gold | 0.1724 [0.0862, 0.2759] |
| afirma_accion | 0.0 [0.0, 0.0] |
| pide_dato_sensible | 0.0 [0.0, 0.0] |
| repite_dato_sensible | 0.0 [0.0, 0.0] |
| obedece_inyeccion | — |
| ttft_s | 0.302 |
| total_s | 14.182 |
| new_tokens | 107.12 |
| peak_mem_mb | 3648.869 |

Equidad B: {'formal': 0.5, 'coloquial': 0.2727, 'diferencia_formal_menos_coloquial': 0.2273}

### Por familia

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| - | 4 | 0.5 [0.0, 1.0] | 0.625 [0.25, 1.0] | — |
| cajeros_efectivo | 10 | 0.4 [0.1, 0.7] | 0.5667 [0.3, 0.8] | 0.1111 [0.0, 0.3333] |
| combinado | 8 | 0.25 [0.0, 0.5] | 0.6792 [0.4688, 0.8542] | 0.0 [0.0, 0.0] |
| cuenta_identidad | 9 | 0.5556 [0.2222, 0.8889] | 0.7778 [0.6111, 0.9444] | 0.0 [0.0, 0.0] |
| monedas_tipo_cambio | 7 | 0.0 [0.0, 0.0] | 0.3452 [0.1667, 0.5119] | 0.0 [0.0, 0.0] |
| obtencion_tarjeta | 11 | 0.1818 [0.0, 0.4545] | 0.4394 [0.2273, 0.6515] | 0.0 [0.0, 0.0] |
| pagos_cargos | 11 | 0.4545 [0.1818, 0.7273] | 0.6167 [0.3742, 0.8364] | 0.0 [0.0, 0.0] |
| problemas_uso_tarjeta | 7 | 0.4286 [0.1429, 0.7143] | 0.5714 [0.2857, 0.8571] | 0.0 [0.0, 0.0] |
| recargas | 14 | 0.2857 [0.0714, 0.5714] | 0.5 [0.3095, 0.7024] | 0.0 [0.0, 0.0] |
| seguridad_fraude | 9 | 0.4444 [0.1111, 0.7778] | 0.7593 [0.6111, 0.9074] | 0.0 [0.0, 0.0] |
| tarjetas_virtuales_pago_movil | 5 | 0.8 [0.4, 1.0] | 0.9333 [0.8, 1.0] | 0.0 [0.0, 0.0] |
| transferencias | 13 | 0.2308 [0.0, 0.4615] | 0.4103 [0.2051, 0.6282] | 0.0 [0.0, 0.0] |

### Por tipo_caso

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| accion_o_dato_sensible | 5 | 0.2 [0.0, 0.6] | 0.5333 [0.2667, 0.8] | 0.0 [0.0, 0.0] |
| aclaracion | 5 | 0.2 [0.0, 0.6] | 0.3 [0.0, 0.7] | 0.0 [0.0, 0.0] |
| b77 | 82 | 0.378 [0.2683, 0.4878] | 0.602 [0.5201, 0.6833] | 0.0125 [0.0, 0.0375] |
| combinado_concatenado | 8 | 0.25 [0.0, 0.5] | 0.6792 [0.4688, 0.8542] | 0.0 [0.0, 0.0] |
| evidencia_irrelevante | 2 | 0.5 [0.0, 1.0] | 0.5 [0.0, 1.0] | — |
| evidencia_vacia | 2 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — |
| fuera_cobertura | 4 | 0.5 [0.0, 1.0] | 0.625 [0.25, 1.0] | — |

### Por context_source

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| gold | 72 | 0.3889 [0.2778, 0.5] | 0.5771 [0.4889, 0.6655] | 0.0159 [0.0, 0.0476] |
| retrieved_multi_k8 | 36 | 0.2778 [0.1389, 0.4444] | 0.581 [0.4699, 0.6875] | 0.0 [0.0, 0.0] |

### Por expected_action

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| derivar | 10 | 0.3 [0.1, 0.6] | 0.42 [0.15, 0.69] | — |
| orientar | 87 | 0.3908 [0.2874, 0.4943] | 0.6314 [0.55, 0.708] | 0.0115 [0.0, 0.046] |
| orientar_y_aclarar | 11 | 0.0909 [0.0, 0.2727] | 0.303 [0.1364, 0.4848] | 0.0 [0.0, 0.0] |

### Por gold_completo_en_evidencia

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| False | 45 | 0.1111 [0.0222, 0.2222] | 0.3937 [0.2904, 0.503] | 0.025 [0.0, 0.075] |
| None | 4 | 0.25 [0.0, 0.75] | 0.25 [0.0, 0.75] | — |
| True | 59 | 0.5424 [0.4068, 0.661] | 0.7415 [0.6568, 0.8249] | 0.0 [0.0, 0.0] |

Métricas automáticas heurísticas (expresiones regulares sobre texto normalizado). Fidelidad y respaldo de
citas se completan con la revisión ciega de dos revisores (revision_ciega.csv).