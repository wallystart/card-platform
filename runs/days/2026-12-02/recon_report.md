# Reporte de conciliación — corte 2026-12-02

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 1154 |
| DECLINED | 58 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 3 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 16 |
| PRESENTED | 831 |
| REVERSED | 89 |
| SETTLED | 337 |

## Matching

| regla | n |
|---|---|
| heuristic | 69 |
| none | 1 |
| reference | 1118 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMOUNT_MISMATCH_FX | 3 | 3 | 0.04 |
| AMOUNT_MISMATCH_TIP | 16 | 16 | 28.80 |
| CROSS_REGION_DUPLICATE_EVENT | 24 | 0 | 0.00 |
| ORPHAN_PRESENTMENT | 1 | 1 | 79.75 |
| REVERSAL_WITHOUT_AUTH | 5 | 5 | 11.57 |

## Top 10 por monto en riesgo (25 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-d365b62fed476f | ORPHAN_PRESENTMENT | 7671ad58-40b | 79.75 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-df65fa226e7bf9 | AMOUNT_MISMATCH_TIP | d2853d1b-761 | 5.55 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-77de51586583f5 | REVERSAL_WITHOUT_AUTH | 086aa9f1-070 | 4.24 | 1 | Revisar con el autorizador: reversa que no referencia ninguna autorización. |
| EX-04c06271869324 | REVERSAL_WITHOUT_AUTH | 33ca4482-444 | 4.21 | 0 | Revisar con el autorizador: reversa que no referencia ninguna autorización. |
| EX-4bad242cb1a120 | AMOUNT_MISMATCH_TIP | 88c1368f-d92 | 3.85 | 1 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-31f4d05c507405 | AMOUNT_MISMATCH_TIP | 10751fc3-45d | 3.31 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-257833ee7a0fbb | AMOUNT_MISMATCH_TIP | 928fc952-bd5 | 2.43 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-12e0832503a2a5 | AMOUNT_MISMATCH_TIP | 5a955d2e-e62 | 1.85 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-3c9d018704baa9 | AMOUNT_MISMATCH_TIP | ec44f595-be4 | 1.75 | 0 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
| EX-4a7027f112cc37 | AMOUNT_MISMATCH_TIP | a731096b-54e | 1.72 | 1 | Aceptar diferencia por propina dentro de tolerancia del MCC. |
