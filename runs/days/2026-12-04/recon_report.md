# Reporte de conciliación — corte 2026-12-04

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 1179 |
| DECLINED | 126 |
| EXCEPTION_AMBIGUOUS | 36 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 13 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 52 |
| EXCEPTION_AMOUNT_MISMATCH_UNEXPLAINED | 3 |
| PRESENTED | 1041 |
| REVERSED | 174 |
| SETTLED | 2190 |

## Matching

| regla | n |
|---|---|
| ambiguous | 34 |
| heuristic | 162 |
| none | 9 |
| reference | 3144 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMBIGUOUS | 34 | 34 | 739.24 |
| AMOUNT_MISMATCH_FX | 13 | 13 | 0.41 |
| AMOUNT_MISMATCH_TIP | 52 | 52 | 91.62 |
| AMOUNT_MISMATCH_UNEXPLAINED | 3 | 3 | 0.15 |
| CROSS_REGION_DUPLICATE_EVENT | 46 | 0 | 0.00 |
| DUPLICATE_PRESENTMENT | 7 | 7 | 104.54 |
| LATE_INCREMENT | 1 | 0 | 0.00 |
| ORPHAN_PRESENTMENT | 9 | 9 | 370.75 |
| REVERSAL_WITHOUT_AUTH | 8 | 8 | 17.54 |
| SCHEMA_DRIFT | 4 | 4 | 0.00 |

## Top 10 por monto en riesgo (126 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-5e4c9bc491594b | AMBIGUOUS | cf01d8fa-06b | 113.37 | 1 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-bdbcf70f9036a9 | AMBIGUOUS | 08727cfc-b0a | 113.37 | 1 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-74753a9e5b2400 | ORPHAN_PRESENTMENT | 9f4b805f-dac | 80.62 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-8bb12c50c84e0d | ORPHAN_PRESENTMENT | 23b26e9d-f84 | 55.26 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-5c2221cacfd993 | ORPHAN_PRESENTMENT | db499dd4-115 | 54.35 | 1 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-48f5ffa7a0fdfc | AMBIGUOUS | dd74bca9-d7a | 50.38 | 0 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-10d220748cca73 | ORPHAN_PRESENTMENT | 384de579-200 | 49.35 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-2fc044882396cf | AMBIGUOUS | 22c60c30-b5d | 43.84 | 0 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-71efefbf2d84ee | AMBIGUOUS | e26f0816-c5b | 43.84 | 0 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-df8119b9212cf8 | ORPHAN_PRESENTMENT | d10697ff-44d | 42.70 | 2 | Disputar con la red / pedir contracargo: presentación sin autorización. |
