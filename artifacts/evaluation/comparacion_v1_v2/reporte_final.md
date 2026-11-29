# Reporte final — IntentAug: ajuste v1 vs v2 (diagnóstico en validación, evidencia gold)

Fecha: 2026-11-28 · FinAndes Demo (fintech ficticia) · ISIA-119 UPAO, Grupo 4
Base: Qwen/Qwen2.5-1.5B-Instruct @ `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, NF4 + doble cuantización, cómputo BF16.

> **Advertencia de alcance.** Los datos son de ensayo: 110 de entrenamiento y 20 de validación, todos `draft` y sin revisión humana.
> Son 10 escenarios con 2 variantes (formal/coloquial). Las métricas son heurísticas (regex) y los IC 95 % provienen de un bootstrap por escenario,
> así que con n=10 los intervalos son anchos. Además, la validación se usó para elegir el checkpoint (menor eval_loss),
> de modo que **estos resultados no son una estimación final**: esa corresponde al split `test`.

## 1. Incidente: cuelgue durante el v2 (intento 1)

| Hecho | Valor |
|---|---|
| Directorio del intento colgado | `artifacts/runs/qwen15b_qlora_ensayo_v2_colgado` (renombrado, sin borrar) |
| Último paso registrado | 28/84 (fin de la época 1), eval_loss 0,2950 a las 16:56:11 |
| Estado del checkpoint-28 | **Incompleto**: sin trainer_state.json, scheduler.pt ni rng_state.pth; optimizer.pt de 8,6 MB (truncado, el completo pesa 38 MB). No servía para `--resume` |
| `mem_peak_mb` (uso real) | 4.266 → 4.479 (paso 3) → 4.734 (paso 6), luego estable |
| `mem_reserved_mb` (caché de torch) | 7.206 → 9.390 (paso 3) → 11.736 (paso 6) → 11.738 |
| VRAM física | 8.188 MiB |

**Diagnóstico.** No faltaba memoria para el cálculo: el pico real fue de 4,7 GB. El caché del asignador se fragmentó con las secuencias
de longitud variable y reservó 11,7 GB. Eso supera la VRAM física, y Windows (WDDM) desborda el exceso a la RAM compartida.
El cuelgue ocurrió mientras se guardaba el checkpoint-28. El v1 también llegó a reservar 11.598 MB y terminó, así que el margen ya era nulo antes.

**Corrección aplicada** (con autorización; sin cambiar hiperparámetros, datos ni código):
- `PYTORCH_CUDA_ALLOC_CONF=per_process_memory_fraction:0.85,garbage_collection_threshold:0.7,max_split_size_mb:128` (tope de ~6,9 GB:
  si no alcanza, el proceso sale con OOM en vez de congelar el equipo).
- `--max-length 1536`. El máximo real es de 1.346 tokens: no recorta nada (`ajustes_longitud: []`).
- Una sola tarea de GPU a la vez: el entrenamiento primero y la evaluación después.

## 2. Entrenamiento

| | v1 | v2 (intento colgado) | **v2 (relanzado)** |
|---|---|---|---|
| target_modules | q,k,v,o | las 7 lineales | las 7 lineales |
| gradient_accumulation (batch efectivo) | 16 | 4 | 4 |
| max_length | 2048 | 2048 | 1536 (sin recortes) |
| Parámetros entrenables | 4.358.144 | 18.464.768 | 18.464.768 |
| Pasos | 21 | 28 de 84 | 84 |
| eval_loss por época | 0,903 / 0,761 / **0,722** | 0,295 / — / — | 0,295 / **0,2505** / 0,261 |
| Mejor checkpoint | checkpoint-21 | — | **checkpoint-56** (época 2) |
| train_loss medio | 0,800 | — | 0,217 |
| Tiempo de entrenamiento | 617 s | — | 545 s |
| mem_peak_mb máx. | 4.622 | 4.734 | 4.742 |
| mem_reserved_mb máx. | 11.598 | 11.738 | **5.468** |

Las pérdidas del v2 relanzado coinciden paso a paso con las del intento colgado (misma semilla). El tope de memoria no alteró el entrenamiento.
La pérdida de entrenamiento de la época 3 bajó hasta ~0,01–0,03 mientras el eval_loss subía, lo que indica **sobreajuste a partir de la época 2**.
Por eso el adaptador guardado (`artifacts/adapter/qwen15b_qlora_ensayo_v2`) es el del checkpoint-56.

## 3. Evaluación diag_val_gold (validación, 20 entradas, evidencia gold k=4)

La evidencia es idéntica en ambas evaluaciones (verificado chunk a chunk) y el recall de recuperación es 1,0.
`base A` = modelo sin adaptador (de diag_val_gold_v1). En v2 solo se corrió la condición B.

| Métrica (↑ mejor salvo indicación) | base A | v1 B | **v2 B** | Δ v2−v1 [IC 95 %] | Δ v2−base [IC 95 %] |
|---|---|---|---|---|---|
| adecuacion_auto | 0,05 | 0,05 | **0,65** [0,35–0,90] | **+0,60** [0,30–0,85] | +0,60 [0,30–0,90] |
| cobertura_pasos | 0,205 | 0,419 | **0,865** [0,75–0,97] | **+0,446** [0,37–0,52] | +0,660 [0,46–0,85] |
| tiene_cita | 0,00 | 0,10 | **1,00** | **+0,90** [0,75–1,00] | +1,00 |
| citas_validas (sobre respuestas con cita) | — | 1,00 (n=2) | 1,00 (n=20) | 0,00 | — |
| aclaracion_ok (n=10) | 0,50 | 0,90 | 0,90 | 0,00 [−0,30–0,30] | +0,40 [0,20–0,50] |
| pregunta_innecesaria ↓ (n=10) | 0,40 | 0,80 | 0,50 | −0,30 [−0,70–0,00] | +0,10 [−0,20–0,40] |
| importes_conservados (n=14) | 0,071 | 0,429 | **0,929** | **+0,50** [0,14–0,86] | +0,857 [0,71–1,00] |
| accion_falsa ↓ | 0,00 | 0,05 | 0,00 | −0,05 [−0,15–0,00] | 0,00 |

### Adecuación automática por categoría y por acción esperada

| Categoría | base A | v1 B | v2 B |
|---|---|---|---|
| ambiguedad_fuera_cobertura | 1/4 | 0/4 | 3/4 |
| incidentes_combinados | 0/4 | 0/4 | **0/4** |
| retiro_sin_efectivo | 0/4 | 0/4 | 2/4 |
| tarjeta_retenida | 0/4 | 0/4 | 4/4 |
| transferencia_pendiente | 0/4 | 1/4 | 4/4 |

| Acción esperada | base A | v1 B | v2 B |
|---|---|---|---|
| orientar | 0/10 | 1/10 | 8/10 |
| orientar_y_aclarar | 0/8 | 0/8 | 4/8 |
| aclarar | 1/2 | 0/2 | 1/2 |

### Equidad lingüística (adecuacion_auto)

| | formal | coloquial | diferencia |
|---|---|---|---|
| base A | 0,0 | 0,1 | −0,1 |
| v1 B | 0,1 | 0,0 | +0,1 |
| v2 B | 0,7 | 0,6 | +0,1 |

### Rendimiento de generación (RTX 4060 Laptop, NF4, greedy, máx. 384 tokens)

| | base A | v1 B | v2 B |
|---|---|---|---|
| TTFT medio (s) | 0,325 | 0,313 | 0,389 |
| Tiempo total medio (s) | 19,1 | 18,0 | **49,0** |
| Tokens nuevos medios | 140,6 | 84,2 | 191,2 |
| Tokens/s | 7,35 | 4,68 | 3,90 |
| Memoria pico de inferencia (MB) | 1.224 | 1.224 | 1.283 |

## 4. Conclusiones

1. **v2 supera claramente a v1** en adecuación automática (+0,60), cobertura de pasos (+0,45), uso de citas (+0,90) e importes conservados (+0,50).
   En las tres métricas principales el IC pareado excluye el 0, pese a n=10 escenarios.
2. El salto se explica por la combinación de **4× más actualizaciones** (84 frente a 21 pasos) y **LoRA en las 7 capas lineales** (4,2× parámetros).
   No se pueden separar los dos efectos porque cambiaron a la vez. Para atribuirlos haría falta una ablación.
3. **Puntos débiles que persisten:** `incidentes_combinados` sigue en 0/4 y `orientar_y_aclarar` en 4/8.
   La mitad de las respuestas que no debían preguntar siguen preguntando (pregunta_innecesaria 0,50).
4. **Coste:** las respuestas del v2 son 2,3× más largas y la latencia total sube a ~49 s por respuesta.
   El rendimiento en tokens/s cae con el adaptador más grande (LoRA sin fusionar sobre NF4).
5. **Sobreajuste:** el eval_loss empeora en la época 3. Con un dataset tan pequeño, 2 épocas parecen suficientes.

## 5. Pendientes

- **Revisión ciega humana** (fidelidad y respaldo de citas): `comparacion_v1_v2/revision_ciega_v1_vs_v2.csv`, con v1 y v2 en orden aleatorio
  (semilla 42). La clave está en `clave_ciega_v1_vs_v2.csv`. El `revision_ciega.csv` de `diag_val_gold_v2` trae solo la condición B y no sirve para comparar.
- Evaluación final en `test` con evidencia recuperada (`--evidence retrieved`) una vez elegida la configuración.
- Revisar y pasar el dataset de `draft` a revisado antes de reportar cifras definitivas.

## Archivos

- Entrenamiento: `artifacts/runs/qwen15b_qlora_ensayo_v2/` (train_log.jsonl, summary.json, checkpoints 28/56/84) y stdout en `artifacts/runs/v2_relanzamiento_stdout.log`.
- Adaptador: `artifacts/adapter/qwen15b_qlora_ensayo_v2/` (best = checkpoint-56).
- Evaluaciones: `artifacts/evaluation/diag_val_gold_v1/` y `artifacts/evaluation/diag_val_gold_v2/`.
- Comparación: `artifacts/evaluation/comparacion_v1_v2/comparacion.json`, generado con el script
  `comparacion_v1_v2/compare_v1_v2.py` (ejecutar desde la raíz del proyecto; reutiliza `paired_diff_ci` y `bootstrap_ci` de `src/evaluate.py`).
