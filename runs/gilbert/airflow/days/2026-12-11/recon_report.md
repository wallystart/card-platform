# Reporte de conciliación — corte 2026-12-11

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 13 |
| DECLINED | 232 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 21 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 115 |
| EXCEPTION_SETTLEMENT_SHORT | 351 |
| EXCEPTION_USDC_AMOUNT_DIFF | 13 |
| EXCEPTION_USDC_MISSING | 103 |
| EXPIRED_AUTH | 39 |
| PRESENTED | 21 |
| RESOLVED_LATE_ARRIVAL | 6 |
| REVERSED | 341 |
| SETTLED | 7071 |

## Matching

| regla | n |
|---|---|
| heuristic | 375 |
| none | 24 |
| reference | 7349 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMOUNT_MISMATCH_FX | 21 | 21 | 0.69 |
| AMOUNT_MISMATCH_TIP | 115 | 115 | 228.28 |
| CROSS_REGION_DUPLICATE_EVENT | 74 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 23 | 23 | 439.58 |
| LATE_PRESENTMENT | 26 | 0 | 0.00 |
| MISSING_PRESENTMENT | 39 | 39 | 629.51 |
| ORPHAN_PRESENTMENT | 24 | 24 | 1,271.90 |
| REVERSAL_WITHOUT_AUTH | 11 | 11 | 26.81 |
| SCHEMA_DRIFT | 21 | 21 | 0.00 |
| SETTLEMENT_SHORT | 3 | 3 | 219.89 |
| USDC_AMOUNT_DIFF | 1 | 1 | 3.67 |
| USDC_MISSING | 1 | 1 | 2,010.48 |

## Top 10 por monto en riesgo (238 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-ee93c74536b13b | USDC_MISSING | B20261206-US | 2,010.48 | 1 | Reclamar la transferencia USDC del lote vencida la tolerancia de confirmación. |
| EX-49c14a097a8d94 | SETTLEMENT_SHORT | B20261203-CO | 116.74 | 7 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8bbbf09a5b248f | ORPHAN_PRESENTMENT | 9fe6484d-189 | 88.88 | 6 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-67e07175a63d78 | ORPHAN_PRESENTMENT | 4661a90c-fde | 87.60 | 3 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-f0abb013fc1304 | ORPHAN_PRESENTMENT | 7a669016-d4b | 85.63 | 5 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-967fdd94509048 | SETTLEMENT_SHORT | B20261204-US | 82.02 | 6 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-c05b3bf5cb24e5 | ORPHAN_PRESENTMENT | 3f6ff65c-0d4 | 81.89 | 6 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-9c952373e329f6 | ORPHAN_PRESENTMENT | 46e5e733-906 | 80.69 | 8 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-d365b62fed476f | ORPHAN_PRESENTMENT | 7671ad58-40b | 79.75 | 9 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-5c9e97ce080bb6 | ORPHAN_PRESENTMENT | 018fa03a-774 | 77.86 | 8 | Disputar con la red / pedir contracargo: presentación sin autorización. |
