# Revisión de datos de José (R2) · importación parcial y errores propagados (12-12-2026)

Fuente: `data/review/por_revisor/*_Jose.csv` (commit 923fefb, rama `revision/jose-r2`, ya integrada en `main`).
Importado con `python src/review.py import-parcial --revisores Jose --escribir`. No se exigieron los archivos de los demás
revisores. Después se aplicó `python src/propagar_revision.py`. Borradores anteriores: `data/archive/raw/pre_revision_jose/`.
Validación final: **0 errores en 823 registros** (803 del dataset + 20 de robustez).

## 1. Qué se importó

| Hoja | Filas de José | approved | in_review | Correcciones aplicadas (approved) | Propuestas guardadas sin aplicar (in_review) | Estado resultante |
|---|---|---|---|---|---|---|
| Test (T1 como 2.º revisor, T3 como 1.º) | 76 | 64 | 12 | 11 filas | 4 filas | **76 `in_review`**: les falta el segundo revisor (el test exige dos) |
| Muestra de train | 47 | 36 | 11 | 5 filas | 10 filas | 36 `approved`, 11 `in_review` |
| Muestra de validation | 13 | 9 | 4 | 5 filas | 3 filas | 9 `approved`, 4 `in_review` |
| Robustez | 5 | 3 | 2 | 0 (ver nota) | 2 filas | 3 `approved`, 2 `in_review` |

- Cada registro guarda su revisión en `revisiones` (revisor, archivo, rol, decisión, comentario, campos corregidos, aplicada o no) y `n_revisores_aprobados`.
- Las correcciones de las filas `in_review` **no se aplicaron**: quedan en `correcciones_propuestas` hasta que se resuelvan.
- La importación es idempotente: reimportar no cambia nada y no pisa `expected_response_original`. Está probado en `tests/test_offline.py`.
- **Nota sobre robustez:** el comentario de José dice «se eliminan canales de atención no incluidos en la evidencia», pero su `respuesta_corregida` es idéntica a la original. No hubo cambio que aplicar.
- **Nota sobre ambigüedad-001/002:** el comentario dice «se corrige el patrón de pregunta, que permitía coincidencias vacías», pero el patrón corregido (`\?`) es igual al original. Solo cambió la acción.

## 2. Tipos de error que encontró José

| # | Tipo | Filas con corrección aprobada | Filas pendientes (in_review) |
|---|---|---|---|
| 1 | **Acción mal etiquetada.** La respuesta orienta de forma condicional y pregunta (`aclarar` → `orientar_y_aclarar`); le falta la pregunta que cambia el paso (`orientar` → `orientar_y_aclarar`), o la pregunta sobra (`aclarar` → `orientar`) | TE-ambiguedad-001-A/B, 002-A/B, 003-A/B; TR-b77-019; VA-b77-041, 047, 062, 076 | TE-b77-039-A/B, TR-b77-318, TR-b77-353 (proponen `aclarar`) |
| 2 | **Afirmación sin respaldo en la evidencia.** «Sí» a recargas por intervalos (G13-v2-011 describe recarga por saldo); bloquear «desde la app» citando solo G10-v2-006; «se carga al saldo» (G08-v1-007 dice «usa el saldo»); promete avisos de cobro | TE-b77-036-A/B, TR-b77-028; TE-b77-042-A/B, TR-b77-109; TR-b77-201, 202, VA-b77-041; VA-b77-017 | — |
| 3 | **Gold o intención que no corresponde a la consulta** (rótulos ruidosos de BANKING77). P. ej.: rechazo de pago con gold de pago revertido; envío exprés con gold de tarjeta por vencer; casas de cambio externas; SWIFT; recarga de cripto; «olvidé mi PIN» con gold de PIN bloqueado | — (ninguna aprobada: requieren cambiar gold y evidencia) | TE-b77-015-A/B, 016-A/B, 039-A/B; TR-b77-054, 140, 162, 209, 268, 307, 313, 315, 352, 353; VA-b77-051, 057, 063 |
| 4 | **Consulta fuera de cobertura respondida con información nacional** (transferencia desde EE. UU. con los plazos de G03 citados como «referencia») | — | TE-b77-052-A/B (propone derivar sin citas) |
| 5 | **Variantes A/B no equivalentes o consulta que añade hechos** | TE-b77-011-B (`query_corregida`: quita «me olvidé», que la fuente no dice) | TE-b77-005-A/B («cantidad incorrecta» frente a «me dio menos») |
| 6 | **Errores de la frase fuente en la variante A** («sigos», «un recarga», tercera persona, «expresarme mi tarjeta»). José no los corrigió porque normalizar A requiere autorización del equipo | — | TE-b77-005-A, 011-A, 037-A; VA-b77-014 |
| 7 | **Canales de atención no respaldados** («Línea de Atención 24 horas o chat de la app» sin un fragmento que los mencione) | Se quitaron en sus respuestas reescritas («Consulte con un asesor») | Comentario en las 5 filas de robustez, sin cambio de texto |

Además, en dos correcciones propuestas (pendientes) hay errores de codificación que conviene arreglar al resolverlas:
«pasí» por «pasó» (TR-b77-307, TR-b77-315) y «dispensí» (comentario de TR-b77-140).

## 3. Errores propagados al resto del dataset

Se buscaron los mismos tipos de error en los registros que José no revisó (`scan` sobre train, validation, test y robustez).

### Corregidos (casos evidentes: mismo error y mismo arreglo que una fila aprobada de José)

| Registro | Tipo | Corrección | Origen |
|---|---|---|---|
| V2-TR-b77-203, V2-TR-b77-205 | 2 | «se carga al saldo de su cuenta» → «utiliza el saldo de la cuenta del titular» | TR-b77-201/202 |
| V2-TR-b77-026 | 2 | «Sí» a recargas por intervalos → describe la recarga por saldo, dice que la evidencia no especifica intervalos y ofrece asesor; acción `derivar` | TR-b77-028, TE-b77-036 |
| V2-TE-ambiguedad-003-A/B | 1 | Se quita la pregunta final. José la declaró redundante y cambió la acción a `orientar`, pero su texto la conservaba. El validador lo marcaba («orientar con pregunta») | su propio comentario |
| V2-VA-b77-017 | — | `required_steps` de 4 a 5, para que coincidan con sus 5 `step_checks` (el validador exige la misma longitud) | su propia corrección |

Cada uno lleva `correccion_propagada` (motivo, origen, campos) y conserva `expected_response_original`.
**Para confirmar por el equipo:** las dos filas del test (ambigüedad-003) se tocaron completando la intención declarada por José,
no un texto suyo.

### Dudosos (no se tocaron; decisión del equipo)

| Tipo | Registros | Por qué es dudoso |
|---|---|---|
| 1 · `aclarar` con orientación | 26 casos de aclaración de train y validation (V3-TR-aclaracion-001…025, V3-VA-aclaracion-002…005, V2-TR-fuera_cobertura-018). Preguntan primero, pero citan y adelantan diferencias, y algunos dan pasos concretos (p. ej. aclaracion-024: «se revierte en hasta 48 horas») | El criterio de José convierte en `orientar_y_aclarar` las respuestas que orientan y preguntan. Estas son sobre todo preguntas con contexto: hace falta un criterio común |
| 4 · internacional con referencia nacional | V2-TR-b77-033, 247, 338, 340 (train) | Mismo patrón que TE-b77-052, que José dejó **pendiente**. Requiere decidir si se deriva sin citas y con G05-v2-003 en la evidencia |
| 7 · canales sin respaldo | 86 respuestas mencionan la Línea de Atención o el chat sin un fragmento que los diga: train 59, validation 15, test 2, robustez 10 | `data/raw/GUIA_RESPUESTAS_v2.md` lo permite expresamente al ofrecer un asesor. José lo objeta. Es una regla de redacción: cambiarla afecta a todo el dataset |
| 3 · gold o intención | No se detecta de forma automática | Ya conocido: TR-b77-388 (README) |
| 6 · erratas de la fuente en A | Solo las 4 que encontró José; la búsqueda automática no halló otras con los mismos patrones | Normalizar la variante A cambia la frase real: requiere autorización |

## 4. Efecto en las particiones

`prepare_data.py` regeneró `data/processed/` (0 excluidos, 0 fugas):

| Partición | Registros | review_status |
|---|---|---|
| train | 545 | 498 draft · 36 approved · 11 in_review |
| validation | 108 | 95 draft · 9 approved · 4 in_review |
| test | 150 | 74 draft · 76 in_review (0 con dos revisores) |
| robustez | 20 | 15 draft · 3 approved · 2 in_review |

Cambian los hashes de train, validation, test y robustez (ver README). **El test se modificó solo con correcciones de revisión
humana** y dos completados de esas correcciones (permitido: todavía no se usó para evaluar). Ninguna decisión de esta sesión miró `test.jsonl`.
