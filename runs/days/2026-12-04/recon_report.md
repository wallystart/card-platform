# Reporte de conciliación — corte 2026-12-04

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 1172 |
| DECLINED | 126 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 7 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 48 |
| EXCEPTION_SETTLEMENT_SHORT | 224 |
| PRESENTED | 1056 |
| REVERSED | 174 |
| SETTLED | 1992 |

## Matching

| regla | n |
|---|---|
| heuristic | 170 |
| none | 7 |
| reference | 3163 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMOUNT_MISMATCH_FX | 7 | 7 | 0.29 |
| AMOUNT_MISMATCH_TIP | 48 | 48 | 101.38 |
| CROSS_REGION_DUPLICATE_EVENT | 47 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 6 | 6 | 124.50 |
| ORPHAN_PRESENTMENT | 7 | 7 | 387.75 |
| REVERSAL_WITHOUT_AUTH | 8 | 8 | 17.54 |
| SCHEMA_DRIFT | 4 | 4 | 0.00 |
| SETTLEMENT_SHORT | 2 | 2 | 137.87 |

## Top 10 por monto en riesgo (78 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-49c14a097a8d94 | SETTLEMENT_SHORT | B20261203-CO | 116.74 | 0 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-9c952373e329f6 | ORPHAN_PRESENTMENT | 46e5e733-906 | 80.69 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-d365b62fed476f | ORPHAN_PRESENTMENT | 7671ad58-40b | 79.75 | 2 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-5c9e97ce080bb6 | ORPHAN_PRESENTMENT | 018fa03a-774 | 77.86 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-aa72efe12710f2 | ORPHAN_PRESENTMENT | 189b9867-136 | 58.43 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-5c2221cacfd993 | ORPHAN_PRESENTMENT | db499dd4-115 | 54.35 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-e9fdbdf5dc22ef | DUPLICATE_PRESENTMENT | 8e6d2f6a-1cf | 52.20 | 0 | Disputar la presentación duplicada y revertir el cargo duplicado al cliente. |
| EX-2df4c7649657eb | DUPLICATE_PRESENTMENT | 9ab4cc47-c5d | 22.80 | 1 | Disputar la presentación duplicada y revertir el cargo duplicado al cliente. |
| EX-53798194f98589 | ORPHAN_PRESENTMENT | ba3ed18d-833 | 22.04 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-d16eab57e0f93f | SETTLEMENT_SHORT | B20261202-US | 21.13 | 1 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
