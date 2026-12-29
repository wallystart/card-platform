# Reporte de conciliación — corte 2026-12-05

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 1146 |
| DECLINED | 154 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 11 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 66 |
| EXCEPTION_SETTLEMENT_SHORT | 351 |
| PRESENTED | 1062 |
| REVERSED | 224 |
| SETTLED | 2921 |

## Matching

| regla | n |
|---|---|
| heuristic | 234 |
| none | 12 |
| reference | 4185 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMOUNT_MISMATCH_FX | 11 | 11 | 0.33 |
| AMOUNT_MISMATCH_TIP | 66 | 66 | 126.85 |
| CROSS_REGION_DUPLICATE_EVENT | 58 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 8 | 8 | 170.75 |
| ORPHAN_PRESENTMENT | 12 | 12 | 617.61 |
| REVERSAL_WITHOUT_AUTH | 8 | 8 | 17.54 |
| SCHEMA_DRIFT | 19 | 19 | 0.00 |
| SETTLEMENT_SHORT | 3 | 3 | 219.89 |

## Top 10 por monto en riesgo (108 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-49c14a097a8d94 | SETTLEMENT_SHORT | B20261203-CO | 116.74 | 1 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8bbbf09a5b248f | ORPHAN_PRESENTMENT | 9fe6484d-189 | 88.88 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-967fdd94509048 | SETTLEMENT_SHORT | B20261204-US | 82.02 | 0 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-c05b3bf5cb24e5 | ORPHAN_PRESENTMENT | 3f6ff65c-0d4 | 81.89 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-9c952373e329f6 | ORPHAN_PRESENTMENT | 46e5e733-906 | 80.69 | 2 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-d365b62fed476f | ORPHAN_PRESENTMENT | 7671ad58-40b | 79.75 | 3 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-5c9e97ce080bb6 | ORPHAN_PRESENTMENT | 018fa03a-774 | 77.86 | 2 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-aa72efe12710f2 | ORPHAN_PRESENTMENT | 189b9867-136 | 58.43 | 2 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-5c2221cacfd993 | ORPHAN_PRESENTMENT | db499dd4-115 | 54.35 | 2 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-e9fdbdf5dc22ef | DUPLICATE_PRESENTMENT | 8e6d2f6a-1cf | 52.20 | 1 | Disputar la presentación duplicada y revertir el cargo duplicado al cliente. |
