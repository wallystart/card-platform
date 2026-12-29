# Reporte de conciliación — corte 2026-12-01

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 840 |
| DECLINED | 28 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 2 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 6 |
| PRESENTED | 329 |
| REVERSED | 33 |

## Matching

| regla | n |
|---|---|
| heuristic | 24 |
| reference | 313 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMOUNT_MISMATCH_FX | 2 | 2 | 0.02 |
| AMOUNT_MISMATCH_TIP | 6 | 6 | 9.56 |
| CROSS_REGION_DUPLICATE_EVENT | 11 | 0 | 0.00 |
| REVERSAL_WITHOUT_AUTH | 4 | 4 | 7.36 |

## Top 10 por monto en riesgo (12 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-77de51586583f5 | REVERSAL_WITHOUT_AUTH | 086aa9f1-070 | 4.24 | 0 | Revisar con el autorizador: reversa que no referencia ninguna autorización. |
| EX-28330bfa7a7225 | AMOUNT_MISMATCH_TIP | 30c074ed-880 | 2.43 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-160264777a9bc0 | AMOUNT_MISMATCH_TIP | 9eec84f9-8eb | 2.04 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-4a7027f112cc37 | AMOUNT_MISMATCH_TIP | a731096b-54e | 1.63 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-4bad242cb1a120 | AMOUNT_MISMATCH_TIP | 88c1368f-d92 | 1.60 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-3e4d2f4f855e1c | REVERSAL_WITHOUT_AUTH | 5e54f8c9-85d | 1.49 | 0 | Revisar con el autorizador: reversa que no referencia ninguna autorización. |
| EX-3cc7d826bb59a5 | AMOUNT_MISMATCH_TIP | 9b532a64-3a6 | 1.48 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-a7db361fabf5f5 | REVERSAL_WITHOUT_AUTH | ce855c89-bb9 | 0.93 | 0 | Revisar con el autorizador: reversa que no referencia ninguna autorización. |
| EX-e43c27cc349cbe | REVERSAL_WITHOUT_AUTH | aa7c4378-fee | 0.70 | 0 | Revisar con el autorizador: reversa que no referencia ninguna autorización. |
| EX-6b66dc37433e22 | AMOUNT_MISMATCH_TIP | 53e8e839-9ea | 0.38 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
