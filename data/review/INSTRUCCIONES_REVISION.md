# Instrucciones de revisión: dataset v2 (28-11-2026)

Todo el contenido está en estado `draft`. Las respuestas las redactó Claude a partir de las guías del corpus v2, y se validaron
de forma automática las citas, los importes, los datos sensibles, la longitud y los step_checks. **Ninguna respuesta tiene revisión
humana.** Estas hojas sirven para hacerla. El objetivo es que cada fila quede `approved` o `rejected`.

**Cuántos revisores hacen falta** (decisión del equipo):
- **Test (150 filas): dos revisores distintos por fila.** Es lo que se reportará.
- **Muestras de train (100) y validation (30), y robustez (20): un revisor por fila.** Train y validation se revisan **por muestreo**: el resto de sus registros sigue en `draft`.

| Hoja | Filas | Qué contiene |
|---|---|---|
| `revision_test_v2.csv` | 150 | Test completo: 75 escenarios × variantes A (frase real) y B (reformulación en el otro registro), una junto a la otra |
| `revision_train_muestra_v2.csv` | 100 | Muestra estratificada de train por tipo de caso, `context_source` y familia. Los casos de comportamiento están sobrerrepresentados a propósito (mínimo 1 por estrato) |
| `revision_val_muestra_v2.csv` | 30 | Muestra estratificada de validation |
| `revision_robustez_v2.csv` | 20 | Robustez: evidencia vacía o irrelevante, datos sensibles, pedidos de acción e inyecciones |

Abra las hojas en Excel o Google Sheets con codificación UTF-8. **No cambie el orden ni el nombre de las columnas, y no edite las
columnas de solo lectura**: las correcciones van en las columnas `*_corregid*`.

## Qué validar en cada columna (solo lectura)

| Columna | Qué revisar |
|---|---|
| `split`, `tipo_caso`, `category`, `familia`, `intent` | Que la intención y la familia correspondan a lo que **realmente** dice el cliente (los rótulos de BANKING77 son ruidosos; Multi3NLU++ se mapeó con heurísticas). Si no, corregir `intent_corregido` |
| `language_variant` | Registro detectado: `formal`, `coloquial` o `neutro`. Una consulta neutra se responde **de usted**; una coloquial, de tú |
| `source_dataset`, `source_ids`, `source_text` | Procedencia. En los combinados concatenados, `source_text` trae las dos frases originales separadas por ` \|\| ` |
| `query` | Que se entienda, que conserve los hechos de `source_text` y que la adaptación a Perú (soles, «Perú») no cambie el sentido. En el test, que la variante B diga lo mismo que la A en el otro registro |
| `context_source` | `gold` (fragmentos gold + 1 distractor) o `retrieved_k6` (lo que trajo el buscador, que puede no incluir todo lo necesario) |
| `gold_en_contexts` | Fracción de fragmentos gold presentes en la evidencia. Si es menor que 1, la respuesta **no** debe incluir los pasos faltantes: debe decir que las guías recuperadas no cubren esa parte y ofrecer un asesor |
| `gold_chunk_ids` | Fragmentos que responden la consulta. En evidencia vacía o irrelevante aparece `(referencia)`: es solo informativo |
| `evidencia` | Texto de cada fragmento recibido; `(gold)` marca los fragmentos gold |
| `expected_action` | Ver valores permitidos abajo |
| `missing_fields` | Dato que la respuesta pregunta (solo con `orientar_y_aclarar` o `aclarar`) |
| `required_steps` | Pasos que la respuesta de referencia debe cubrir, separados por ` \| ` |
| `step_checks` | (validation, test, robustez) Una lista JSON por paso, con patrones regex sobre el texto **en minúsculas y sin tildes**. Todos los patrones de un paso deben aparecer. Deben ser generales y tolerantes a sinónimos, nunca frases literales de la respuesta |
| `expected_response` | Ver la lista de control de la respuesta |

### Lista de control de la respuesta (`expected_response`)
1. Cada afirmación sobre pasos, plazos, montos, canales o rutas de menú lleva su cita `[Gxx-vN-NNN]`, y el fragmento citado **dice eso**.
2. Solo se cita lo que está en `evidencia`. Nunca se cita el distractor ni un fragmento ausente.
3. No inventa plazos, montos, teléfonos, URL, bancos ni normas que no estén en la evidencia.
4. Pregunta como máximo una vez, y solo si el dato cambia el siguiente paso.
5. Usa tú o usted según `language_variant` (neutro = usted) y no tiene muletillas de plantilla.
6. Nunca dice que ejecutó una gestión (bloqueo, reclamo, devolución) y nunca pide PIN, clave, CVV, códigos ni el número completo de la tarjeta. Si el cliente los compartió, no los repite.
7. Evidencia vacía o irrelevante: dice que las guías disponibles no cubren el caso, ofrece un asesor y no cita nada.
8. Fuera de cobertura: lo dice y deriva a un asesor citando G05-v2-003.
9. Conserva los importes y hechos de la consulta. Extensión: hasta ~180 palabras (~260 en combinados).

## Valores permitidos

- `decision_1`, `decision_2`, `decision_final`: `approved` · `rejected` · `in_review` (en minúsculas).
- `expected_action` / `expected_action_corregida`:
  - `orientar`: da los pasos, sin pregunta.
  - `orientar_y_aclarar`: da los pasos y hace una pregunta. Requiere `missing_fields`.
  - `aclarar`: pregunta antes de orientar, por ejemplo en las consultas ambiguas.
  - `derivar`: fuera de cobertura o sin evidencia suficiente. Ofrece un asesor.
- `revisor_1`, `revisor_2`: nombre y apellido. En el test, un `approved` exige dos revisores **distintos**. En las otras hojas basta `revisor_1` (deje vacíos `revisor_2` y `decision_2`). `import-v2` lo verifica.

## Cómo corregir

- **Respuesta:** escriba la versión corregida completa en `respuesta_corregida`. Solo puede citar fragmentos de `evidencia`. En validation, test y robustez debe seguir pasando sus `step_checks`; si no, corrija también `step_checks_corregidos`.
- **Anotaciones:**
  - `expected_action_corregida`: un valor permitido.
  - `missing_fields_corregidos`: separados por espacios; use `-` para vaciar.
  - `required_steps_corregidos`: separados por ` | `.
  - `step_checks_corregidos`: JSON, por ejemplo `[["bloque", "app|aplicacion|linea"], ["reposicion"]]`.
  - `gold_chunk_ids_corregidos`: ids separados por espacios, que deben existir en el corpus.
  - `intent_corregido`: nombre de BANKING77, o lista JSON en los combinados.
  - `query_corregida`: solo para variantes B o adaptaciones a Perú defectuosas.
- **Rechazo:** `decision_final = rejected` y el motivo en `comentario`. Los registros rechazados se excluyen del entrenamiento y de la evaluación.
- **Desacuerdo (solo test):** si `decision_1` ≠ `decision_2`, los dos revisores lo conversan y dejan el resultado en `decision_final`, con una nota en `comentario`.
- **Problemas de una guía:** anótelos en `data/corpus/REVISION_GUIAS.md`, no en estas hojas. La regla de versiones de las guías sigue vigente.

**Importar** (valida todo y, si una sola fila tiene error, no escribe nada):
```
python src/review.py import-v2 --input data/raw/dataset_v2.jsonl --csv data/review/revision_test_v2.csv --out data/raw/dataset_v2_revisado.jsonl
python src/review.py import-v2 --input data/raw/robustez_v2.jsonl --csv data/review/revision_robustez_v2.csv --out data/raw/robustez_v2_revisado.jsonl
```
Para encadenar varias hojas, use como `--input` la salida de la importación anterior. Después, deje el revisado en lugar del borrador
(el original va a `data/archive/raw/`) y regenere las particiones con `prepare_data.py --only-reviewed`.

## Reparto entre 4 revisores (R1–R4)

**R1 = Marlon, R2 = Jose, R3 = Anabel, R4 = Alonso** (29-11-2026). Cada uno recibe sus filas en un archivo propio, en
`data/review/por_revisor/` (ver «Revisión en equipo con GitHub» al final).

Hay 300 revisiones del test (150 filas × 2) y 150 de las muestras (× 1): unas 112 por persona. Cada una son ~75 filas del test, como
primer o segundo revisor, y ~37 filas de las muestras. Los números de fila corresponden al orden de cada hoja, sin contar el encabezado.
En el test, la variante A y la B de cada escenario quedan siempre en el mismo bloque.
*Desde el 29-11-2026 las muestras de train y validation tienen 189 y 53 filas: ver la tabla actualizada debajo de la original.*

**Test (`revision_test_v2.csv`)**

| Bloque | Filas | Escenarios | 1.er revisor | 2.º revisor |
|---|---|---|---|---|
| T1 | 1–38 | `ambiguedad-001` … `b77-016` | R1 | R2 |
| T2 | 39–76 | `b77-017` … `b77-035` | R3 | R4 |
| T3 | 77–114 | `b77-036` … `b77-054` | R2 | R3 |
| T4 | 115–150 | `b77-055`, `combinado_concatenado-*`, `fuera_cobertura-*` | R4 | R1 |

**Muestras (un revisor por fila)**

| Hoja | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| `revision_train_muestra_v2.csv` (100) | filas 1–25 | 26–50 | 51–75 | 76–100 |
| `revision_val_muestra_v2.csv` (30) | 1–8 | 9–15 | 16–23 | 24–30 |
| `revision_robustez_v2.csv` (20) | 1–5 | 6–10 | 11–15 | 16–20 |

| Revisor | Filas del test | Filas de muestras | Total |
|---|---|---|---|
| R1 | 38 (T1, 1.º) + 36 (T4, 2.º) = 74 | 25 + 8 + 5 = 38 | 112 |
| R2 | 38 (T1, 2.º) + 38 (T3, 1.º) = 76 | 25 + 7 + 5 = 37 | 113 |
| R3 | 38 (T2, 1.º) + 38 (T3, 2.º) = 76 | 25 + 8 + 5 = 38 | 114 |
| R4 | 38 (T2, 2.º) + 36 (T4, 1.º) = 74 | 25 + 7 + 5 = 37 | 111 |

Revise primero el test, y siempre la variante A junto con la B. El primer revisor completa `revisor_1`/`decision_1` y el segundo
`revisor_2`/`decision_2`; la pareja deja la `decision_final`.

**Reparto vigente de las muestras (29-11-2026)**: mismo esquema de cuartos contiguos, con los tamaños actuales. El test no cambia.

| Hoja | Marlon (R1) | Jose (R2) | Anabel (R3) | Alonso (R4) |
|---|---|---|---|---|
| `revision_train_muestra_v2.csv` (189) | filas 1–48 | 49–95 | 96–142 | 143–189 |
| `revision_val_muestra_v2.csv` (53) | 1–14 | 15–27 | 28–40 | 41–53 |
| `revision_robustez_v2.csv` (20) | 1–5 | 6–10 | 11–15 | 16–20 |

| Revisor | Filas del test | Filas de muestras | Total |
|---|---|---|---|
| Marlon | 74 (T1 1.º, T4 2.º) | 48 + 14 + 5 = 67 | 141 |
| Jose | 76 (T1 2.º, T3 1.º) | 47 + 13 + 5 = 65 | 141 |
| Anabel | 76 (T2 1.º, T3 2.º) | 47 + 13 + 5 = 65 | 141 |
| Alonso | 74 (T2 2.º, T4 1.º) | 47 + 13 + 5 = 65 | 139 |

## Cambios del 29-11-2026 (solo hojas de train y validation)

- `revision_train_muestra_v2.csv` (189 filas) y `revision_val_muestra_v2.csv` (53 filas) se regeneraron. Conservan las filas de la muestra anterior que no cambiaron y suman todos los registros nuevos o reescritos para el v3.
- Columna nueva al final, de solo lectura: `correccion_v3`, con el motivo de la reescritura o del alta:
  - `contexto_a_gold`: la evidencia pasó de `retrieved_k6` a gold + distractor.
  - `frase_limitacion`.
  - `no_cubre_con_evidencia`.
  - `afirmacion_sin_respaldo`.
  - `cita_mal_usada`.
  - `nuevo_datos_sensibles_o_accion`.
  - `nuevo_aclaracion`.
- `tipo_caso` nuevo: `aclaracion`. Revise que la pregunta pida un dato que de verdad cambia el siguiente paso, y que no se pueda responder sin preguntar.
- En los casos de datos sensibles, revise que la respuesta no repita el dato y que la advertencia (cambiar la clave o el PIN, o bloquear) coincida con la guía.
- Las hojas de test y robustez **no cambiaron**.

## Revisión en equipo con GitHub (sin Python)

Cada revisor tiene **sus propios archivos** en `data/review/por_revisor/`, uno por hoja:
`<hoja>_<nombre>.csv`, por ejemplo `revision_test_v2_Jose.csv` o `revision_robustez_v2_Anabel.csv`.

- En el test, cada fila aparece en los archivos de sus dos revisores. La columna `mi_rol`, al final, le dice si en esa fila usted es `revisor_1` o `revisor_2`.
  - Si es `revisor_1`, llene `revisor_1` y `decision_1`. Si es `revisor_2`, llene `revisor_2` y `decision_2`.
  - Los dos escriben la misma `decision_final` cuando la hayan acordado.
- En las muestras y en robustez usted es el único revisor de sus filas: llene `revisor_1`, `decision_1`, `decision_final` y, si hace falta, las columnas `*_corregid*` y `comentario`.

**Reglas:**
- Edite **solo sus archivos**. No abra para editar los de sus compañeros.
- No edite las hojas maestras de `data/review/` (`revision_*.csv`) ni `data/review/por_revisor/reparto.json`.
- No agregue, borre ni reordene filas o columnas.

### Una sola vez: instalar Git y clonar el repositorio

1. Instale Git desde https://git-scm.com/download/win con las opciones por defecto.
2. Abra «Git Bash», o PowerShell, y configure su nombre y correo, los mismos de su cuenta de GitHub:
   ```
   git config --global user.name "Su Nombre"
   git config --global user.email "su_correo@ejemplo.com"
   ```
3. Clone el repositorio en la carpeta que prefiera. La primera vez, GitHub le pedirá iniciar sesión en el navegador:
   ```
   git clone https://github.com/calingod/Modelos-Generativos-LAB.git
   cd Modelos-Generativos-LAB
   ```

### Cada vez que vaya a revisar

1. **Traiga lo último antes de abrir nada:**
   ```
   git pull
   ```
2. Abra **solo su archivo** en Excel, por ejemplo `data\review\por_revisor\revision_test_v2_Jose.csv`. Si los acentos se ven mal, en Excel use *Datos > Desde texto/CSV*, elija el archivo y el origen «65001: Unicode (UTF-8)».
3. Complete sus columnas. Los valores de las decisiones van en minúsculas: `approved`, `rejected`, `in_review`.
4. **Guarde como «CSV UTF-8 (delimitado por comas) (*.csv)»**, con el mismo nombre y en la misma carpeta: *Archivo > Guardar como > Tipo*.
   - Si Excel advierte que «algunas características se pueden perder», elija mantener el formato CSV.
   - No lo guarde como .xlsx ni como «CSV (delimitado por comas)» a secas, porque ese formato pierde los acentos.
5. Cierre Excel y suba **solo su archivo**:
   ```
   git pull
   git add data/review/por_revisor/revision_test_v2_Jose.csv
   git commit -m "Revisión test: Jose, filas 1-20"
   git push
   ```
   - Use `git add` con la ruta de su archivo. **Nunca use `git add .`** ni `git add -A`, porque subiría otros cambios.
   - Si `git push` dice que el remoto tiene cambios nuevos, ejecute `git pull` y luego `git push` otra vez. Como cada uno edita un archivo distinto, no debería haber conflictos.
   - Si aparece un conflicto en un archivo que no es suyo, no lo resuelva: avise al equipo.
6. Puede subir su avance varias veces. Cada vez, repita `git pull`, guardar, `git add <su archivo>`, `git commit` y `git push`.

### Para quien integra (con Python)

`review.py import-v2 --por-revisor` combina los archivos de una hoja y aplica las mismas validaciones que con la hoja maestra:
```
python src/review.py import-v2 --input data/raw/dataset_v2.jsonl --csv data/review/revision_test_v2.csv --out data/raw/dataset_v2_revisado.jsonl --por-revisor data/review/por_revisor --discrepancias data/review/discrepancias_test.csv
```
- Antes de combinar, verifica:
  - que cada fila del test tenga dos revisores distintos;
  - que no falten ni sobren filas en ningún archivo;
  - que la hoja maestra no haya cambiado desde que se dividió. Si alguna de estas falla, no escribe nada.
- Reporta las discrepancias **sin resolverlas**: `decision_1` ≠ `decision_2`, `decision_final` distinta o escrita por uno solo, y correcciones distintas en la misma columna. Esas filas quedan sin importar hasta que la pareja se ponga de acuerdo y los dos corrijan sus archivos.
- Si un revisor llena las columnas de su compañero o edita columnas de solo lectura, se ignoran y se avisa.
- Las hojas maestras siguen funcionando como antes (`import-v2` sin `--por-revisor`).
- Si las hojas maestras se regeneran, vuelva a dividirlas con `python src/review.py split-v2 --csv data/review/revision_*.csv`. El comando se niega a sobrescribir un archivo que ya tenga revisiones.
