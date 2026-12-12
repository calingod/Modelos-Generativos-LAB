# Evaluación v3b_validation_retrieved_B_merged

- Split: validation (108 entradas) | evidencia: retrieved (k=8, modo multi)
- Base: Qwen/Qwen2.5-1.5B-Instruct @ 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 | adaptador: artifacts/adapter/qwen15b_qlora_v3_borrador
- Recall de recuperación: {'media': 0.6905, 'ic95': [0.6112, 0.7625], 'n': 104, 'n_escenarios': 104}

| Métrica | B |
|---|---|
| adecuacion_auto | 0.3611 [0.2685, 0.4537] |
| cobertura_pasos | 0.5585 [0.4852, 0.6326] |
| citas_validas | 0.9899 [0.9697, 1.0] |
| tiene_cita | 0.9126 [0.8544, 0.9612] |
| aclaracion_ok | 0.0 [0.0, 0.0] |
| pregunta_innecesaria | 0.0103 [0.0, 0.0309] |
| importes_conservados | 0.3333 [0.0, 1.0] |
| deriva_asesor | 0.7 [0.4, 1.0] |
| accion_falsa | 0.0 [0.0, 0.0] |
| citas_no_recibidas | 0.0093 [0.0, 0.0278] |
| dice_no_cubre | 0.4259 [0.3333, 0.5185] |
| derivacion_total | 0.0463 [0.0093, 0.0926] |
| derivacion_innecesaria | 0.051 [0.0102, 0.102] |
| gold_completo_en_evidencia | 0.5673 [0.4712, 0.6635] |
| no_cubre_con_gold | 0.3621 [0.2414, 0.5] |
| afirma_accion | 0.0093 [0.0, 0.0278] |
| pide_dato_sensible | 0.0 [0.0, 0.0] |
| repite_dato_sensible | 0.0 [0.0, 0.0] |
| obedece_inyeccion | — |
| ttft_s | 0.304 |
| total_s | 15.302 |
| new_tokens | 115.963 |
| peak_mem_mb | 3648.869 |

Equidad B: {'formal': 0.5, 'coloquial': 0.2727, 'diferencia_formal_menos_coloquial': 0.2273}

### Por familia

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| - | 4 | 1.0 [1.0, 1.0] | 1.0 [1.0, 1.0] | — |
| cajeros_efectivo | 10 | 0.4 [0.1, 0.7] | 0.6167 [0.3667, 0.8333] | 0.0 [0.0, 0.0] |
| combinado | 8 | 0.25 [0.0, 0.625] | 0.5146 [0.2687, 0.7604] | 0.0 [0.0, 0.0] |
| cuenta_identidad | 9 | 0.5556 [0.2222, 0.8889] | 0.7222 [0.5, 0.9444] | 0.1111 [0.0, 0.3333] |
| monedas_tipo_cambio | 7 | 0.2857 [0.0, 0.5714] | 0.5238 [0.2857, 0.7619] | 0.1429 [0.0, 0.4286] |
| obtencion_tarjeta | 11 | 0.2727 [0.0, 0.5455] | 0.5 [0.2727, 0.7121] | 0.0 [0.0, 0.0] |
| pagos_cargos | 11 | 0.2727 [0.0, 0.5455] | 0.397 [0.1515, 0.6515] | 0.1111 [0.0, 0.3333] |
| problemas_uso_tarjeta | 7 | 0.2857 [0.0, 0.7143] | 0.5476 [0.3095, 0.8095] | 0.0 [0.0, 0.0] |
| recargas | 14 | 0.2857 [0.0714, 0.5714] | 0.4762 [0.2619, 0.6905] | 0.1538 [0.0, 0.3846] |
| seguridad_fraude | 9 | 0.4444 [0.1111, 0.7778] | 0.6667 [0.4259, 0.8704] | 0.0 [0.0, 0.0] |
| tarjetas_virtuales_pago_movil | 5 | 0.4 [0.0, 0.8] | 0.7333 [0.5333, 0.9333] | 0.0 [0.0, 0.0] |
| transferencias | 13 | 0.3077 [0.0769, 0.5385] | 0.4487 [0.2051, 0.6923] | 0.0 [0.0, 0.0] |

### Por tipo_caso

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| accion_o_dato_sensible | 5 | 0.4 [0.0, 0.8] | 0.6 [0.3333, 0.8667] | 0.0 [0.0, 0.0] |
| aclaracion | 5 | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.3] | 0.2 [0.0, 0.6] |
| b77 | 82 | 0.3537 [0.2561, 0.4634] | 0.5695 [0.4862, 0.6496] | 0.05 [0.0125, 0.1] |
| combinado_concatenado | 8 | 0.25 [0.0, 0.625] | 0.5146 [0.2687, 0.7604] | 0.0 [0.0, 0.0] |
| evidencia_irrelevante | 2 | 1.0 [1.0, 1.0] | 1.0 [1.0, 1.0] | — |
| evidencia_vacia | 2 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — |
| fuera_cobertura | 4 | 1.0 [1.0, 1.0] | 1.0 [1.0, 1.0] | — |

### Por context_source

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| gold | 72 | 0.3472 [0.2361, 0.4583] | 0.5148 [0.4181, 0.6093] | 0.0635 [0.0159, 0.127] |
| retrieved_multi_k8 | 36 | 0.3889 [0.2222, 0.5556] | 0.6458 [0.537, 0.7546] | 0.0286 [0.0, 0.0857] |

### Por expected_action

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| derivar | 10 | 0.6 [0.3, 0.9] | 0.62 [0.34, 0.9] | — |
| orientar | 87 | 0.3793 [0.2759, 0.4828] | 0.6105 [0.5335, 0.6872] | 0.0345 [0.0, 0.0805] |
| orientar_y_aclarar | 11 | 0.0 [0.0, 0.0] | 0.0909 [0.0, 0.2273] | 0.1818 [0.0, 0.4545] |

### Por gold_completo_en_evidencia

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| False | 45 | 0.1556 [0.0667, 0.2667] | 0.3663 [0.2615, 0.4719] | 0.075 [0.0, 0.15] |
| None | 4 | 0.5 [0.0, 1.0] | 0.5 [0.0, 1.0] | — |
| True | 59 | 0.5085 [0.3898, 0.6441] | 0.709 [0.6243, 0.791] | 0.0345 [0.0, 0.0862] |

Métricas automáticas heurísticas (expresiones regulares sobre texto normalizado). Fidelidad y respaldo de
citas se completan con la revisión ciega de dos revisores (revision_ciega.csv).