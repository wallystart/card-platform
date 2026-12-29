# Reporte de conciliación — corte 2026-12-03

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 1171 |
| DECLINED | 95 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 5 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 37 |
| EXCEPTION_SETTLEMENT_SHORT | 93 |
| PRESENTED | 1048 |
| REVERSED | 132 |
| SETTLED | 1075 |

## Matching

| regla | n |
|---|---|
| heuristic | 127 |
| none | 6 |
| reference | 2134 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMOUNT_MISMATCH_FX | 5 | 5 | 0.27 |
| AMOUNT_MISMATCH_TIP | 37 | 37 | 83.15 |
| CROSS_REGION_DUPLICATE_EVENT | 36 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 3 | 3 | 45.55 |
| ORPHAN_PRESENTMENT | 6 | 6 | 373.12 |
| REVERSAL_WITHOUT_AUTH | 7 | 7 | 17.02 |
| SCHEMA_DRIFT | 1 | 1 | 0.00 |
| SETTLEMENT_SHORT | 1 | 1 | 21.13 |

## Top 10 por monto en riesgo (59 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-9c952373e329f6 | ORPHAN_PRESENTMENT | 46e5e733-906 | 80.69 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-d365b62fed476f | ORPHAN_PRESENTMENT | 7671ad58-40b | 79.75 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-5c9e97ce080bb6 | ORPHAN_PRESENTMENT | 018fa03a-774 | 77.86 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-aa72efe12710f2 | ORPHAN_PRESENTMENT | 189b9867-136 | 58.43 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-5c2221cacfd993 | ORPHAN_PRESENTMENT | db499dd4-115 | 54.35 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-2df4c7649657eb | DUPLICATE_PRESENTMENT | 9ab4cc47-c5d | 22.80 | 0 | Disputar la presentación duplicada y revertir el cargo duplicado al cliente. |
| EX-53798194f98589 | ORPHAN_PRESENTMENT | ba3ed18d-833 | 22.04 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-d16eab57e0f93f | SETTLEMENT_SHORT | B20261202-US | 21.13 | 0 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-09772e9b4abce2 | DUPLICATE_PRESENTMENT | ab1aa8ea-399 | 13.73 | 0 | Disputar la presentación duplicada y revertir el cargo duplicado al cliente. |
| EX-6454b29cd7e19f | DUPLICATE_PRESENTMENT | e4188571-384 | 9.02 | 0 | Disputar la presentación duplicada y revertir el cargo duplicado al cliente. |
