# Reporte de conciliación — corte 2026-12-09

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 110 |
| DECLINED | 232 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 21 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 114 |
| EXCEPTION_SETTLEMENT_SHORT | 351 |
| EXPIRED_AUTH | 28 |
| PRESENTED | 374 |
| RESOLVED_LATE_ARRIVAL | 7 |
| REVERSED | 341 |
| SETTLED | 6748 |

## Matching

| regla | n |
|---|---|
| heuristic | 370 |
| none | 24 |
| reference | 7268 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMOUNT_MISMATCH_FX | 21 | 21 | 0.69 |
| AMOUNT_MISMATCH_TIP | 114 | 114 | 227.53 |
| CROSS_REGION_DUPLICATE_EVENT | 74 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 23 | 23 | 439.58 |
| LATE_PRESENTMENT | 15 | 0 | 0.00 |
| MISSING_PRESENTMENT | 28 | 28 | 575.77 |
| ORPHAN_PRESENTMENT | 24 | 24 | 1,271.90 |
| REVERSAL_WITHOUT_AUTH | 11 | 11 | 26.81 |
| SCHEMA_DRIFT | 21 | 21 | 0.00 |
| SETTLEMENT_SHORT | 3 | 3 | 219.89 |

## Top 10 por monto en riesgo (224 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-49c14a097a8d94 | SETTLEMENT_SHORT | B20261203-CO | 116.74 | 5 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8bbbf09a5b248f | ORPHAN_PRESENTMENT | 9fe6484d-189 | 88.88 | 4 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-67e07175a63d78 | ORPHAN_PRESENTMENT | 4661a90c-fde | 87.60 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-f0abb013fc1304 | ORPHAN_PRESENTMENT | 7a669016-d4b | 85.63 | 3 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-967fdd94509048 | SETTLEMENT_SHORT | B20261204-US | 82.02 | 4 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-c05b3bf5cb24e5 | ORPHAN_PRESENTMENT | 3f6ff65c-0d4 | 81.89 | 4 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-9c952373e329f6 | ORPHAN_PRESENTMENT | 46e5e733-906 | 80.69 | 6 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-d365b62fed476f | ORPHAN_PRESENTMENT | 7671ad58-40b | 79.75 | 7 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-5c9e97ce080bb6 | ORPHAN_PRESENTMENT | 018fa03a-774 | 77.86 | 6 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-57e34d11d164f3 | ORPHAN_PRESENTMENT | b907c07f-afd | 76.04 | 2 | Disputar con la red / pedir contracargo: presentación sin autorización. |
