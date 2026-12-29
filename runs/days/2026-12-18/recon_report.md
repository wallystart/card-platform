# Reporte de conciliación — corte 2026-12-18

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| DECLINED | 232 |
| EXCEPTION_AMBIGUOUS | 81 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 25 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 114 |
| EXCEPTION_AMOUNT_MISMATCH_UNEXPLAINED | 5 |
| EXCEPTION_SETTLEMENT_SHORT | 1146 |
| EXCEPTION_USDC_MISSING | 148 |
| EXPIRED_AUTH | 40 |
| REVERSED | 341 |
| SETTLED | 6220 |

## Matching

| regla | n |
|---|---|
| ambiguous | 85 |
| heuristic | 375 |
| none | 24 |
| reference | 7306 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMBIGUOUS | 85 | 85 | 1,535.89 |
| AMOUNT_MISMATCH_FX | 25 | 25 | 0.82 |
| AMOUNT_MISMATCH_TIP | 114 | 114 | 212.08 |
| AMOUNT_MISMATCH_UNEXPLAINED | 5 | 5 | 0.21 |
| CROSS_REGION_DUPLICATE_EVENT | 75 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 23 | 23 | 480.66 |
| LATE_INCREMENT | 1 | 0 | 0.00 |
| LATE_PRESENTMENT | 39 | 0 | 0.00 |
| MISSING_PRESENTMENT | 40 | 40 | 755.97 |
| ORPHAN_PRESENTMENT | 24 | 24 | 1,067.17 |
| REVERSAL_WITHOUT_AUTH | 11 | 11 | 26.81 |
| SCHEMA_DRIFT | 21 | 21 | 0.00 |
| SETTLEMENT_SHORT | 5 | 5 | 674.68 |
| USDC_AMOUNT_DIFF | 1 | 1 | 0.30 |
| USDC_MISSING | 2 | 2 | 3,028.37 |

## Top 10 por monto en riesgo (335 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-ee93c74536b13b | USDC_MISSING | B20261206-US | 2,465.09 | 8 | Reclamar la transferencia USDC del lote vencida la tolerancia de confirmación. |
| EX-a9028e7f76c518 | USDC_MISSING | B20261209-US | 563.28 | 5 | Reclamar la transferencia USDC del lote vencida la tolerancia de confirmación. |
| EX-6fd1ac87968cb5 | SETTLEMENT_SHORT | B20261204-AR | 263.79 | 13 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-b9a560c1c6196a | SETTLEMENT_SHORT | B20261206-AR | 167.08 | 11 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8ebb86802f2ed9 | MISSING_PRESENTMENT | 0881977b-feb | 146.09 | 12 | Liberar el saldo retenido de la autorización vencida (propuesta, requiere humano). |
| EX-5e4c9bc491594b | AMBIGUOUS | cf01d8fa-06b | 113.37 | 15 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-bdbcf70f9036a9 | AMBIGUOUS | 08727cfc-b0a | 113.37 | 15 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-a6f7f13cd351c6 | SETTLEMENT_SHORT | B20261204-MX | 113.04 | 13 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8bbbf09a5b248f | ORPHAN_PRESENTMENT | 9fe6484d-189 | 88.88 | 13 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-e143d207e3d074 | ORPHAN_PRESENTMENT | 2b4c5b40-e5d | 87.04 | 10 | Disputar con la red / pedir contracargo: presentación sin autorización. |
