# Reporte de conciliación — corte 2026-12-06

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 1201 |
| DECLINED | 191 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 14 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 83 |
| EXCEPTION_SETTLEMENT_SHORT | 351 |
| EXPIRED_AUTH | 9 |
| PRESENTED | 1025 |
| RESOLVED_LATE_ARRIVAL | 1 |
| REVERSED | 277 |
| SETTLED | 3983 |

## Matching

| regla | n |
|---|---|
| heuristic | 279 |
| none | 14 |
| reference | 5194 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMOUNT_MISMATCH_FX | 14 | 14 | 0.43 |
| AMOUNT_MISMATCH_TIP | 83 | 83 | 159.33 |
| CROSS_REGION_DUPLICATE_EVENT | 69 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 16 | 16 | 292.90 |
| LATE_PRESENTMENT | 1 | 0 | 0.00 |
| MISSING_PRESENTMENT | 9 | 9 | 138.11 |
| ORPHAN_PRESENTMENT | 14 | 14 | 774.40 |
| REVERSAL_WITHOUT_AUTH | 10 | 10 | 22.34 |
| SCHEMA_DRIFT | 19 | 19 | 0.00 |
| SETTLEMENT_SHORT | 3 | 3 | 219.89 |

## Top 10 por monto en riesgo (149 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-49c14a097a8d94 | SETTLEMENT_SHORT | B20261203-CO | 116.74 | 2 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8bbbf09a5b248f | ORPHAN_PRESENTMENT | 9fe6484d-189 | 88.88 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-f0abb013fc1304 | ORPHAN_PRESENTMENT | 7a669016-d4b | 85.63 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-967fdd94509048 | SETTLEMENT_SHORT | B20261204-US | 82.02 | 1 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-c05b3bf5cb24e5 | ORPHAN_PRESENTMENT | 3f6ff65c-0d4 | 81.89 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-9c952373e329f6 | ORPHAN_PRESENTMENT | 46e5e733-906 | 80.69 | 3 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-d365b62fed476f | ORPHAN_PRESENTMENT | 7671ad58-40b | 79.75 | 4 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-5c9e97ce080bb6 | ORPHAN_PRESENTMENT | 018fa03a-774 | 77.86 | 3 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-a17c5663f17fa9 | ORPHAN_PRESENTMENT | 566a2522-89e | 71.16 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-aa72efe12710f2 | ORPHAN_PRESENTMENT | 189b9867-136 | 58.43 | 3 | Disputar con la red / pedir contracargo: presentación sin autorización. |
