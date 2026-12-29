# Reporte de conciliación — corte 2026-12-03

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 1181 |
| DECLINED | 95 |
| EXCEPTION_AMBIGUOUS | 23 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 7 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 36 |
| EXCEPTION_AMOUNT_MISMATCH_UNEXPLAINED | 2 |
| EXCEPTION_LATE_INCREMENT | 1 |
| PRESENTED | 1033 |
| REVERSED | 132 |
| SETTLED | 1156 |

## Matching

| regla | n |
|---|---|
| ambiguous | 23 |
| heuristic | 123 |
| none | 6 |
| reference | 2116 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMBIGUOUS | 23 | 23 | 527.46 |
| AMOUNT_MISMATCH_FX | 7 | 7 | 0.20 |
| AMOUNT_MISMATCH_TIP | 36 | 36 | 61.59 |
| AMOUNT_MISMATCH_UNEXPLAINED | 2 | 2 | 0.12 |
| CROSS_REGION_DUPLICATE_EVENT | 36 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 4 | 4 | 57.60 |
| LATE_INCREMENT | 1 | 0 | 0.00 |
| ORPHAN_PRESENTMENT | 6 | 6 | 236.69 |
| REVERSAL_WITHOUT_AUTH | 7 | 7 | 17.02 |
| SCHEMA_DRIFT | 1 | 1 | 0.00 |

## Top 10 por monto en riesgo (85 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-5e4c9bc491594b | AMBIGUOUS | cf01d8fa-06b | 113.37 | 0 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-bdbcf70f9036a9 | AMBIGUOUS | 08727cfc-b0a | 113.37 | 0 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-74753a9e5b2400 | ORPHAN_PRESENTMENT | 9f4b805f-dac | 80.62 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-5c2221cacfd993 | ORPHAN_PRESENTMENT | db499dd4-115 | 54.35 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-df8119b9212cf8 | ORPHAN_PRESENTMENT | d10697ff-44d | 42.70 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-6c9be77aaf3ae7 | AMBIGUOUS | 6cdc4fc2-e46 | 36.92 | 1 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-cb6f9103e1d109 | AMBIGUOUS | 6c695837-634 | 36.92 | 1 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-5f61758ca2495a | ORPHAN_PRESENTMENT | 7f3ce15a-429 | 29.64 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-a3f19dea503ca1 | AMBIGUOUS | 7400dd40-76f | 28.96 | 1 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-b8dc96cfaee8ae | DUPLICATE_PRESENTMENT | 2c440d2a-808 | 23.09 | 0 | Disputar la presentación duplicada y revertir el cargo duplicado al cliente. |
