# Reporte de conciliación — corte 2026-12-14

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| DECLINED | 232 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 21 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 115 |
| EXCEPTION_SETTLEMENT_SHORT | 351 |
| EXCEPTION_USDC_AMOUNT_DIFF | 13 |
| EXCEPTION_USDC_MISSING | 124 |
| EXPIRED_AUTH | 39 |
| RESOLVED_LATE_ARRIVAL | 3 |
| REVERSED | 341 |
| SETTLED | 7087 |

## Matching

| regla | n |
|---|---|
| heuristic | 376 |
| none | 24 |
| reference | 7361 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMOUNT_MISMATCH_FX | 21 | 21 | 0.69 |
| AMOUNT_MISMATCH_TIP | 115 | 115 | 228.28 |
| CROSS_REGION_DUPLICATE_EVENT | 74 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 23 | 23 | 439.58 |
| LATE_PRESENTMENT | 39 | 0 | 0.00 |
| MISSING_PRESENTMENT | 39 | 39 | 652.85 |
| ORPHAN_PRESENTMENT | 24 | 24 | 1,271.90 |
| REVERSAL_WITHOUT_AUTH | 11 | 11 | 26.81 |
| SCHEMA_DRIFT | 21 | 21 | 0.00 |
| SETTLEMENT_SHORT | 3 | 3 | 219.89 |
| USDC_AMOUNT_DIFF | 1 | 1 | 3.67 |
| USDC_MISSING | 2 | 2 | 2,495.84 |

## Top 10 por monto en riesgo (239 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-ee93c74536b13b | USDC_MISSING | B20261206-US | 2,010.48 | 4 | Reclamar la transferencia USDC del lote vencida la tolerancia de confirmación. |
| EX-a9028e7f76c518 | USDC_MISSING | B20261209-US | 485.36 | 1 | Reclamar la transferencia USDC del lote vencida la tolerancia de confirmación. |
| EX-49c14a097a8d94 | SETTLEMENT_SHORT | B20261203-CO | 116.74 | 10 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8bbbf09a5b248f | ORPHAN_PRESENTMENT | 9fe6484d-189 | 88.88 | 9 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-67e07175a63d78 | ORPHAN_PRESENTMENT | 4661a90c-fde | 87.60 | 6 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-f0abb013fc1304 | ORPHAN_PRESENTMENT | 7a669016-d4b | 85.63 | 8 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-967fdd94509048 | SETTLEMENT_SHORT | B20261204-US | 82.02 | 9 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-c05b3bf5cb24e5 | ORPHAN_PRESENTMENT | 3f6ff65c-0d4 | 81.89 | 9 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-9c952373e329f6 | ORPHAN_PRESENTMENT | 46e5e733-906 | 80.69 | 11 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-d365b62fed476f | ORPHAN_PRESENTMENT | 7671ad58-40b | 79.75 | 12 | Disputar con la red / pedir contracargo: presentación sin autorización. |
