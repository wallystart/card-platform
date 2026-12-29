# Reporte de conciliación — corte 2026-12-05

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 1151 |
| DECLINED | 154 |
| EXCEPTION_AMBIGUOUS | 41 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 15 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 61 |
| EXCEPTION_AMOUNT_MISMATCH_UNEXPLAINED | 4 |
| EXCEPTION_LATE_INCREMENT | 1 |
| EXCEPTION_SETTLEMENT_SHORT | 553 |
| PRESENTED | 1068 |
| REVERSED | 224 |
| SETTLED | 2681 |

## Matching

| regla | n |
|---|---|
| ambiguous | 41 |
| heuristic | 232 |
| none | 15 |
| reference | 4161 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMBIGUOUS | 41 | 41 | 804.05 |
| AMOUNT_MISMATCH_FX | 15 | 15 | 0.47 |
| AMOUNT_MISMATCH_TIP | 61 | 61 | 120.17 |
| AMOUNT_MISMATCH_UNEXPLAINED | 4 | 4 | 0.19 |
| CROSS_REGION_DUPLICATE_EVENT | 56 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 10 | 10 | 178.26 |
| LATE_INCREMENT | 2 | 0 | 0.00 |
| ORPHAN_PRESENTMENT | 15 | 15 | 733.41 |
| REVERSAL_WITHOUT_AUTH | 8 | 8 | 17.54 |
| SCHEMA_DRIFT | 19 | 19 | 0.00 |
| SETTLEMENT_SHORT | 2 | 2 | 376.83 |

## Top 10 por monto en riesgo (156 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-6fd1ac87968cb5 | SETTLEMENT_SHORT | B20261204-AR | 263.79 | 0 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-5e4c9bc491594b | AMBIGUOUS | cf01d8fa-06b | 113.37 | 2 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-bdbcf70f9036a9 | AMBIGUOUS | 08727cfc-b0a | 113.37 | 2 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-a6f7f13cd351c6 | SETTLEMENT_SHORT | B20261204-MX | 113.04 | 0 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8bbbf09a5b248f | ORPHAN_PRESENTMENT | 9fe6484d-189 | 88.88 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-c05b3bf5cb24e5 | ORPHAN_PRESENTMENT | 3f6ff65c-0d4 | 81.89 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-74753a9e5b2400 | ORPHAN_PRESENTMENT | 9f4b805f-dac | 80.62 | 2 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-30664bd65b749c | ORPHAN_PRESENTMENT | 6f29ecb2-584 | 69.04 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-8bb12c50c84e0d | ORPHAN_PRESENTMENT | 23b26e9d-f84 | 55.26 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-5c2221cacfd993 | ORPHAN_PRESENTMENT | db499dd4-115 | 54.35 | 2 | Disputar con la red / pedir contracargo: presentación sin autorización. |
