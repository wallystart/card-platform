# Reporte de conciliación — corte 2026-12-09

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 115 |
| DECLINED | 232 |
| EXCEPTION_AMBIGUOUS | 67 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 25 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 114 |
| EXCEPTION_AMOUNT_MISMATCH_UNEXPLAINED | 5 |
| EXCEPTION_SETTLEMENT_SHORT | 1146 |
| EXPIRED_AUTH | 39 |
| PRESENTED | 387 |
| RESOLVED_LATE_ARRIVAL | 7 |
| REVERSED | 341 |
| SETTLED | 5874 |

## Matching

| regla | n |
|---|---|
| ambiguous | 71 |
| heuristic | 369 |
| none | 24 |
| reference | 7211 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMBIGUOUS | 71 | 71 | 1,196.23 |
| AMOUNT_MISMATCH_FX | 25 | 25 | 0.82 |
| AMOUNT_MISMATCH_TIP | 114 | 114 | 212.08 |
| AMOUNT_MISMATCH_UNEXPLAINED | 5 | 5 | 0.21 |
| CROSS_REGION_DUPLICATE_EVENT | 75 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 22 | 22 | 473.20 |
| LATE_INCREMENT | 1 | 0 | 0.00 |
| LATE_PRESENTMENT | 15 | 0 | 0.00 |
| MISSING_PRESENTMENT | 39 | 39 | 844.51 |
| ORPHAN_PRESENTMENT | 24 | 24 | 1,067.17 |
| REVERSAL_WITHOUT_AUTH | 11 | 11 | 26.81 |
| SCHEMA_DRIFT | 21 | 21 | 0.00 |
| SETTLEMENT_SHORT | 5 | 5 | 674.68 |

## Top 10 por monto en riesgo (316 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-6fd1ac87968cb5 | SETTLEMENT_SHORT | B20261204-AR | 263.79 | 4 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-b9a560c1c6196a | SETTLEMENT_SHORT | B20261206-AR | 167.08 | 2 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8ebb86802f2ed9 | MISSING_PRESENTMENT | 0881977b-feb | 146.09 | 3 | Liberar el saldo retenido de la autorización vencida (propuesta, requiere humano). |
| EX-5e4c9bc491594b | AMBIGUOUS | cf01d8fa-06b | 113.37 | 6 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-bdbcf70f9036a9 | AMBIGUOUS | 08727cfc-b0a | 113.37 | 6 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-a6f7f13cd351c6 | SETTLEMENT_SHORT | B20261204-MX | 113.04 | 4 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8bbbf09a5b248f | ORPHAN_PRESENTMENT | 9fe6484d-189 | 88.88 | 4 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-e143d207e3d074 | ORPHAN_PRESENTMENT | 2b4c5b40-e5d | 87.04 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-c05b3bf5cb24e5 | ORPHAN_PRESENTMENT | 3f6ff65c-0d4 | 81.89 | 4 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-74753a9e5b2400 | ORPHAN_PRESENTMENT | 9f4b805f-dac | 80.62 | 6 | Disputar con la red / pedir contracargo: presentación sin autorización. |
