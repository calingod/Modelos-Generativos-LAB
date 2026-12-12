# Hiperparámetros de IntentAug: valores, origen y evidencia (12-12-2026)

Pedido del profesor. **En esta sesión no se entrenó nada.** Todo lo que sigue sale de la configuración y de los runs que ya
existen en `artifacts/runs/` y de la medición del buscador de esta sesión (`artifacts/evaluation/retrieval_k/`).
Ninguna decisión usó `data/processed/test.jsonl`.

«Informe» = valor de la propuesta del proyecto (`configs/train_qlora.yaml`, run v1). «Añadido» = no estaba en el informe;
se fijó al implementar (README, «Decisiones de implementación»). «Decisión posterior» = se cambió después, con la evidencia indicada.

## 1. Recuperación (RAG)

| Hiperparámetro | Valor actual | Origen | Evidencia | Explorado |
|---|---|---|---|---|
| Embedder | `intfloat/multilingual-e5-small` @ `614241f6…` | Informe | 760 frases: acierto de guía 0.946 con dense k=6 | No se compararon otros embedders |
| Fragmentación | 1 sección = 1 fragmento (máx. 300 tokens E5, solape 50; el mayor tiene 122) | Añadido | 107 fragmentos, ninguno partido | No |
| Modo de búsqueda | **multi** (E5 por cláusula, ≥ 2 fragmentos por cláusula) | Decisión posterior (12-12-2026) | Combinados de validation: recall 0.375 (dense k=6) → 0.696 (multi k=6) → 0.762 (multi k=8). Ver `retrieval_k/tabla.md` | dense, hybrid (BM25 + E5, RRF), multi, multi_hybrid, doc (medido el 28-11) |
| k (fragmentos) | **8** | Decisión posterior (12-12-2026). Antes: 4 en la demo y 6 en la evaluación | Ver la tabla de k en `retrieval_k/tabla.md` y la recomendación del README | 4, 6, 8, 10 en los 4 modos |
| Política de historial | **seguimiento**: el turno previo del usuario entra en la búsqueda solo si la consulta es corta y con referencia («¿y cuánto demora?») o sin términos del dominio | Decisión posterior (12-12-2026). Antes: siempre los 2 últimos turnos | Demo: «Mi PIN es 1234» + «el cajero no me devolvió la tarjeta» recuperaba fragmentos de PIN (G09) y no G01-v2-001 (CTRL-01) | siempre / seguimiento / nunca, solo en casos de control |
| Anclas de seguridad | Sí: G04-v1-002 si la consulta trae un dato sensible; G05-v2-003 si nombra un tema fuera de cobertura | Decisión posterior (12-12-2026) | E5 no acercaba «Mi PIN es 1234» a G04-v1-002 ni «préstamo personal» a G05-v2-003 (CTRL-03, CTRL-04) | Con y sin anclas, en todos los modos y valores de k |
| BM25 (solo hybrid) | k1 1.5, b 0.75, RRF k 60, plural quitado | Añadido (lematización: 12-12-2026) | hybrid baja el acierto de guía en las 760 frases (0.911 frente a 0.946 con k=6) | No se ajustaron k1, b ni RRF |

## 2. Entrenamiento (QLoRA)

| Hiperparámetro | Valor (v3) | Origen | Evidencia en los runs | Explorado |
|---|---|---|---|---|
| Modelo base | Qwen2.5-1.5B-Instruct @ `989aa798…` | Informe | — | No (el 7B no cabe con holgura en 8 GB) |
| Cuantización | NF4, doble cuantización, cómputo bf16 | Informe | Pico real 4.6–4.7 GB en v1, v2 y v3 borrador | No |
| Rango r | 16 | Informe | — | **No** |
| alpha | 32 (alpha/r = 2) | Informe | — | **No** |
| Dropout LoRA | 0.05 | Informe | — | **No** |
| Módulos LoRA | Las 7 lineales (q, k, v, o, gate, up, down): 18.5 M parámetros entrenables | Decisión posterior (v2, 28-11). Informe: q, k, v, o (4.4 M) | v1 → v2, **cambiando a la vez** la acumulación de 16 a 4. Con los mismos datos (110 train / 20 val): eval_loss 0.722 → 0.251; adecuación automática en validation con evidencia gold 0.05 → 0.65 (+0.60 [0.30, 0.85]); cobertura de pasos 0.419 → 0.865 | Solo dos combinaciones; **no se separó el efecto de cada cambio** |
| Acumulación de gradiente | 4 (batch 1 por dispositivo, batch efectivo 4) | Decisión posterior (v2). Informe: 16 | v1 hacía solo 21 pasos en 3 épocas (7 por época); v2 hace 84 con los mismos datos y v3 borrador 381 (545 train) | 16 y 4 (junto con los módulos) |
| Learning rate | 2e-4 | Informe | — | **No** |
| Scheduler | Coseno | Añadido | — | No |
| Warmup | 5 % de los pasos | Añadido | — | No |
| Épocas | 3, quedándose con el checkpoint de menor eval_loss | Informe | **v3 borrador**: eval_loss 0.439 / **0.367** / 0.384 y pérdida media de entrenamiento 0.674 / 0.356 / 0.194. Mejor: época 2 (checkpoint-254); en la época 3 el entrenamiento sigue bajando y la validación sube: **sobreajuste**. v2: 0.295 / **0.251** / 0.261 (mismo patrón). v1: 0.903 / 0.761 / **0.722** (sin sobreajuste con 21 pasos) | Solo 3; la selección por eval_loss hace de *early stopping* |
| Optimizador | paged_adamw_8bit, weight decay 0, max_grad_norm 0.3 | Añadido | — | No |
| max_length | 1536 | Decisión posterior (28-11). Informe: 2048 | Máximo real de los datos actuales: 1 299 tokens en train y 1 226 en validation (manifest del 12-12-2026; el dataset de ensayo v1 llegaba a 1 346); no se recorta nada. Con 2048, el asignador de PyTorch llegó a **reservar 11.6–11.7 GB** (v1 y el v2 que colgó la laptop); con 1536 y `PYTORCH_CUDA_ALLOC_CONF`, 5.4–5.5 GB | 2048 y 1536 |
| Semillas | Entrenamiento 42, partición 2026 | Añadido | Las pérdidas del v2 relanzado coinciden paso a paso con las del intento colgado | — |
| Gradient checkpointing | Sí | Añadido | Necesario para caber en 8 GB | No |

## 3. Decodificación

| Hiperparámetro | Valor | Origen | Evidencia |
|---|---|---|---|
| Decodificación | Greedy (`do_sample=False`) | Informe | Igual para A y B |
| max_new_tokens | 512 | Decisión posterior (28-11). Antes: 384 | Las referencias combinadas del test v1 llegaban a 465 tokens |

## 4. Memoria y tiempo (RTX 4060 Laptop, 8 GB)

| Run | Datos | Pasos | Tiempo de entrenamiento | Pico real (alloc) | Reservado máx. |
|---|---|---|---|---|---|
| v1 (informe) | 110 / 20 | 21 | 617 s | 4 622 MB | 11 598 MB (max_length 2048) |
| v2 (7 módulos, acum. 4) | 110 / 20 | 84 | 545 s | 4 742 MB | 5 468 MB (con `PYTORCH_CUDA_ALLOC_CONF`, 1536) |
| v3 borrador | 505 / 100 | 381 | 2 674 s (~45 min) | 4 651 MB | ~5 440 MB |

## 5. Lo que no se exploró

- **Learning rate, r, alpha y dropout**: se usaron los valores del informe sin barrido.
- **El efecto por separado** de los módulos LoRA y de la acumulación: v1 → v2 cambió las dos cosas a la vez.
- **Número de épocas** distinto de 3. La curva del v3 sugiere que 2 bastan; con 3 se elige igual la época 2 por eval_loss.
- Scheduler, warmup y weight decay.
- Varias semillas por configuración: no hay varianza entre corridas, así que diferencias pequeñas de eval_loss no son concluyentes.
- Un criterio de selección distinto de eval_loss (por ejemplo, adecuación en validation o casos de control).

## 6. Barrido mínimo propuesto (prompt 10C, **no ejecutado**)

Con los datos actuales de train (545) y validation (108), sin `test.jsonl`, un entrenamiento a la vez, con
`PYTORCH_CUDA_ALLOC_CONF` y `HF_HUB_OFFLINE=1`. Un YAML por run; `configs/train_qlora_v3.yaml` no se toca.

| Run | Cambio respecto de la base | Pregunta |
|---|---|---|
| base | v3: lr 2e-4, r 16, alpha 32, 3 épocas, acumulación 4, 7 módulos | Referencia con los datos revisados |
| lr 1e-4 | learning rate | ¿Menos sobreajuste en la época 3? |
| lr 3e-4 | learning rate | ¿Converge antes sin degradar? |
| r 8 / alpha 16 | rango (alpha/r = 2 fijo) | ¿Basta un adaptador más chico? |
| r 32 / alpha 64 | rango | ¿Ayuda más capacidad? (más memoria) |

**Costo estimado:** el v3 borrador tardó 2 674 s con 505 ejemplos. Con 545 son unos **48 min** por run, más ~2 min de evaluación
por época y ~5 min de casos de control (`src/run_control.py`): **~55 min por run, ~4.5 h de GPU** en total. r 32 usa algo más de
memoria (estimado: < 5.5 GB reales, dentro del tope de 6.9 GB). Criterios: eval_loss por época y mejor época, memoria, tiempo y
casos de control. Si ninguna configuración mejora con claridad a la base, se mantiene la base. Con una sola semilla, una diferencia
de eval_loss menor que ~0.01 no debería decidir nada.
