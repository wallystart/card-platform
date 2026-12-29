# Reporte de conciliación — corte 2026-12-07

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 1211 |
| DECLINED | 232 |
| EXCEPTION_AMBIGUOUS | 61 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 21 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 86 |
| EXCEPTION_AMOUNT_MISMATCH_UNEXPLAINED | 5 |
| EXCEPTION_SETTLEMENT_SHORT | 873 |
| EXPIRED_AUTH | 26 |
| PRESENTED | 1193 |
| RESOLVED_LATE_ARRIVAL | 3 |
| REVERSED | 328 |
| SETTLED | 4313 |

## Matching

| regla | n |
|---|---|
| ambiguous | 64 |
| heuristic | 321 |
| none | 20 |
| reference | 6190 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMBIGUOUS | 64 | 64 | 1,146.43 |
| AMOUNT_MISMATCH_FX | 21 | 21 | 0.71 |
| AMOUNT_MISMATCH_TIP | 86 | 86 | 164.15 |
| AMOUNT_MISMATCH_UNEXPLAINED | 5 | 5 | 0.21 |
| CROSS_REGION_DUPLICATE_EVENT | 75 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 17 | 17 | 407.09 |
| LATE_INCREMENT | 1 | 0 | 0.00 |
| LATE_PRESENTMENT | 4 | 0 | 0.00 |
| MISSING_PRESENTMENT | 26 | 26 | 623.09 |
| ORPHAN_PRESENTMENT | 20 | 20 | 928.39 |
| REVERSAL_WITHOUT_AUTH | 11 | 11 | 26.81 |
| SCHEMA_DRIFT | 21 | 21 | 0.00 |
| SETTLEMENT_SHORT | 3 | 3 | 543.91 |

## Top 10 por monto en riesgo (253 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-6fd1ac87968cb5 | SETTLEMENT_SHORT | B20261204-AR | 263.79 | 2 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-b9a560c1c6196a | SETTLEMENT_SHORT | B20261206-AR | 167.08 | 0 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8ebb86802f2ed9 | MISSING_PRESENTMENT | 0881977b-feb | 146.09 | 1 | Liberar el saldo retenido de la autorización vencida (propuesta, requiere humano). |
| EX-5e4c9bc491594b | AMBIGUOUS | cf01d8fa-06b | 113.37 | 4 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-bdbcf70f9036a9 | AMBIGUOUS | 08727cfc-b0a | 113.37 | 4 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-a6f7f13cd351c6 | SETTLEMENT_SHORT | B20261204-MX | 113.04 | 2 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8bbbf09a5b248f | ORPHAN_PRESENTMENT | 9fe6484d-189 | 88.88 | 2 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-c05b3bf5cb24e5 | ORPHAN_PRESENTMENT | 3f6ff65c-0d4 | 81.89 | 2 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-74753a9e5b2400 | ORPHAN_PRESENTMENT | 9f4b805f-dac | 80.62 | 4 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-30664bd65b749c | ORPHAN_PRESENTMENT | 6f29ecb2-584 | 69.04 | 2 | Disputar con la red / pedir contracargo: presentación sin autorización. |
