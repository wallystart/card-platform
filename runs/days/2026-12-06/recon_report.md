# Reporte de conciliación — corte 2026-12-06

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 1231 |
| DECLINED | 191 |
| EXCEPTION_AMBIGUOUS | 45 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 18 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 73 |
| EXCEPTION_AMOUNT_MISMATCH_UNEXPLAINED | 5 |
| EXCEPTION_SETTLEMENT_SHORT | 554 |
| EXPIRED_AUTH | 11 |
| PRESENTED | 1003 |
| RESOLVED_LATE_ARRIVAL | 1 |
| REVERSED | 277 |
| SETTLED | 3749 |

## Matching

| regla | n |
|---|---|
| ambiguous | 46 |
| heuristic | 278 |
| none | 16 |
| reference | 5138 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMBIGUOUS | 46 | 46 | 852.71 |
| AMOUNT_MISMATCH_FX | 18 | 18 | 0.51 |
| AMOUNT_MISMATCH_TIP | 73 | 73 | 142.14 |
| AMOUNT_MISMATCH_UNEXPLAINED | 5 | 5 | 0.21 |
| CROSS_REGION_DUPLICATE_EVENT | 68 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 13 | 13 | 285.45 |
| LATE_INCREMENT | 1 | 0 | 0.00 |
| LATE_PRESENTMENT | 1 | 0 | 0.00 |
| MISSING_PRESENTMENT | 11 | 11 | 346.86 |
| ORPHAN_PRESENTMENT | 16 | 16 | 786.17 |
| REVERSAL_WITHOUT_AUTH | 10 | 10 | 22.34 |
| SCHEMA_DRIFT | 19 | 19 | 0.00 |
| SETTLEMENT_SHORT | 2 | 2 | 376.83 |

## Top 10 por monto en riesgo (194 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-6fd1ac87968cb5 | SETTLEMENT_SHORT | B20261204-AR | 263.79 | 1 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8ebb86802f2ed9 | MISSING_PRESENTMENT | 0881977b-feb | 146.09 | 0 | Liberar el saldo retenido de la autorización vencida (propuesta, requiere humano). |
| EX-5e4c9bc491594b | AMBIGUOUS | cf01d8fa-06b | 113.37 | 3 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-bdbcf70f9036a9 | AMBIGUOUS | 08727cfc-b0a | 113.37 | 3 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-a6f7f13cd351c6 | SETTLEMENT_SHORT | B20261204-MX | 113.04 | 1 | Reclamar a la red la diferencia del lote (pedido de ajuste). |
| EX-8bbbf09a5b248f | ORPHAN_PRESENTMENT | 9fe6484d-189 | 88.88 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-c05b3bf5cb24e5 | ORPHAN_PRESENTMENT | 3f6ff65c-0d4 | 81.89 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-74753a9e5b2400 | ORPHAN_PRESENTMENT | 9f4b805f-dac | 80.62 | 3 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-30664bd65b749c | ORPHAN_PRESENTMENT | 6f29ecb2-584 | 69.04 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-5a948bbba772e9 | DUPLICATE_PRESENTMENT | 9d3387c1-020 | 60.62 | 0 | Disputar la presentación duplicada y revertir el cargo duplicado al cliente. |
