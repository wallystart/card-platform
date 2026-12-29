# Reporte de conciliación — corte 2026-12-01

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 833 |
| DECLINED | 28 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 3 |
| PRESENTED | 337 |
| REVERSED | 33 |

## Matching

| regla | n |
|---|---|
| heuristic | 24 |
| reference | 316 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMOUNT_MISMATCH_TIP | 3 | 3 | 6.85 |
| CROSS_REGION_DUPLICATE_EVENT | 11 | 0 | 0.00 |
| REVERSAL_WITHOUT_AUTH | 4 | 4 | 7.36 |

## Top 10 por monto en riesgo (7 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-77de51586583f5 | REVERSAL_WITHOUT_AUTH | 086aa9f1-070 | 4.24 | 0 | Revisar con el autorizador: reversa que no referencia ninguna autorización. |
| EX-4bad242cb1a120 | AMOUNT_MISMATCH_TIP | 88c1368f-d92 | 3.85 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-4a7027f112cc37 | AMOUNT_MISMATCH_TIP | a731096b-54e | 1.72 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-3e4d2f4f855e1c | REVERSAL_WITHOUT_AUTH | 5e54f8c9-85d | 1.49 | 0 | Revisar con el autorizador: reversa que no referencia ninguna autorización. |
| EX-6b66dc37433e22 | AMOUNT_MISMATCH_TIP | 53e8e839-9ea | 1.28 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-a7db361fabf5f5 | REVERSAL_WITHOUT_AUTH | ce855c89-bb9 | 0.93 | 0 | Revisar con el autorizador: reversa que no referencia ninguna autorización. |
| EX-e43c27cc349cbe | REVERSAL_WITHOUT_AUTH | aa7c4378-fee | 0.70 | 0 | Revisar con el autorizador: reversa que no referencia ninguna autorización. |
