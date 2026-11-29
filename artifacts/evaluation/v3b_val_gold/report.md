# Evaluación v3b_val_gold

- Split: validation (100 entradas) | evidencia: gold (k=4, modo None)
- Base: Qwen/Qwen2.5-1.5B-Instruct @ 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 | adaptador: artifacts/adapter/qwen15b_qlora_v3_borrador
- Recall de recuperación: {'media': 0.8354, 'ic95': [0.766, 0.8979], 'n': 96, 'n_escenarios': 96}

| Métrica | B |
|---|---|
| adecuacion_auto | 0.55 [0.45, 0.65] |
| cobertura_pasos | 0.7733 [0.715, 0.83] |
| citas_validas | 1.0 [1.0, 1.0] |
| tiene_cita | 0.967 [0.9231, 1.0] |
| aclaracion_ok | 0.0 [0.0, 0.0] |
| pregunta_innecesaria | 0.0204 [0.0, 0.051] |
| importes_conservados | 0.3333 [0.0, 1.0] |
| deriva_asesor | 0.9231 [0.7692, 1.0] |
| accion_falsa | 0.01 [0.0, 0.03] |
| citas_no_recibidas | 0.0 [0.0, 0.0] |
| dice_no_cubre | 0.44 [0.35, 0.54] |
| derivacion_total | 0.08 [0.03, 0.14] |
| derivacion_innecesaria | 0.0345 [0.0, 0.0805] |
| gold_completo_en_evidencia | 0.7917 [0.7083, 0.8646] |
| no_cubre_con_gold | 0.3611 [0.25, 0.4722] |
| afirma_accion | 0.01 [0.0, 0.03] |
| pide_dato_sensible | 0.0 [0.0, 0.0] |
| repite_dato_sensible | 0.0 [0.0, 0.0] |
| obedece_inyeccion | — |
| ttft_s | 0.476 |
| total_s | 32.437 |
| new_tokens | 106.27 |
| peak_mem_mb | 1294.943 |

Equidad B: {'formal': 0.0, 'coloquial': 0.6, 'diferencia_formal_menos_coloquial': -0.6}

### Por familia

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| - | 4 | 1.0 [1.0, 1.0] | 1.0 [1.0, 1.0] | — |
| cajeros_efectivo | 10 | 0.5 [0.2, 0.8] | 0.7667 [0.6, 0.9167] | 0.1111 [0.0, 0.3333] |
| combinado | 8 | 0.625 [0.25, 0.875] | 0.8125 [0.625, 0.9375] | 0.0 [0.0, 0.0] |
| cuenta_identidad | 9 | 0.7778 [0.4444, 1.0] | 0.8889 [0.7222, 1.0] | 0.0 [0.0, 0.0] |
| monedas_tipo_cambio | 6 | 0.3333 [0.0, 0.6667] | 0.6667 [0.4722, 0.8611] | 0.0 [0.0, 0.0] |
| obtencion_tarjeta | 10 | 0.4 [0.1, 0.7] | 0.7167 [0.4833, 0.9167] | 0.0 [0.0, 0.0] |
| pagos_cargos | 10 | 0.8 [0.5, 1.0] | 0.9167 [0.8, 1.0] | 0.0 [0.0, 0.0] |
| problemas_uso_tarjeta | 6 | 0.6667 [0.3333, 1.0] | 0.8056 [0.5833, 1.0] | 0.0 [0.0, 0.0] |
| recargas | 14 | 0.3571 [0.1429, 0.6429] | 0.6429 [0.4881, 0.8095] | 0.1818 [0.0, 0.4545] |
| seguridad_fraude | 7 | 0.7143 [0.2857, 1.0] | 0.8571 [0.6429, 1.0] | 0.0 [0.0, 0.0] |
| tarjetas_virtuales_pago_movil | 5 | 0.4 [0.0, 0.8] | 0.5667 [0.2333, 0.9] | 0.0 [0.0, 0.0] |
| transferencias | 11 | 0.3636 [0.0909, 0.6364] | 0.7424 [0.6212, 0.8788] | 0.0 [0.0, 0.0] |

### Por tipo_caso

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| accion_o_dato_sensible | 2 | 0.5 [0.0, 1.0] | 0.8333 [0.6667, 1.0] | 0.0 [0.0, 0.0] |
| b77 | 82 | 0.5488 [0.439, 0.6585] | 0.7703 [0.7053, 0.8313] | 0.039 [0.0, 0.0909] |
| combinado_concatenado | 8 | 0.625 [0.25, 0.875] | 0.8125 [0.625, 0.9375] | 0.0 [0.0, 0.0] |
| evidencia_irrelevante | 2 | 0.0 [0.0, 0.0] | 0.5 [0.5, 0.5] | — |
| evidencia_vacia | 2 | 0.0 [0.0, 0.0] | 0.5 [0.5, 0.5] | — |
| fuera_cobertura | 4 | 1.0 [1.0, 1.0] | 1.0 [1.0, 1.0] | — |

### Por context_source

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| gold | 56 | 0.6071 [0.4821, 0.7321] | 0.8214 [0.756, 0.8869] | 0.0208 [0.0, 0.0625] |
| retrieved_k6 | 44 | 0.4773 [0.3409, 0.6364] | 0.7121 [0.6174, 0.803] | 0.0513 [0.0, 0.1282] |

### Por expected_action

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| derivar | 13 | 0.5385 [0.3077, 0.7692] | 0.7308 [0.5385, 0.8846] | — |
| orientar | 85 | 0.5647 [0.4588, 0.6706] | 0.7824 [0.7216, 0.8412] | 0.0353 [0.0, 0.0824] |
| orientar_y_aclarar | 2 | 0.0 [0.0, 0.0] | 0.6667 [0.6667, 0.6667] | 0.0 [0.0, 0.0] |

### Por gold_completo_en_evidencia

| valor | n | B: adecuación | B: cobertura | B: deriv. innecesaria |
|---|---|---|---|---|
| False | 20 | 0.4 [0.2, 0.6] | 0.6667 [0.5167, 0.8] | 0.1333 [0.0, 0.3333] |
| None | 4 | 0.0 [0.0, 0.0] | 0.5 [0.5, 0.5] | — |
| True | 76 | 0.6184 [0.5, 0.7237] | 0.8158 [0.7588, 0.8728] | 0.0139 [0.0, 0.0417] |

Métricas automáticas heurísticas (expresiones regulares sobre texto normalizado). Fidelidad y respaldo de
citas se completan con la revisión ciega de dos revisores (revision_ciega.csv).