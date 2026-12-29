# Reporte de conciliación — corte 2026-12-02

Datos sintéticos. Ninguna acción monetaria se ejecutó: las propuestas quedan en `pendiente_humano`.

## Estados de transacción

| estado | n |
|---|---|
| AUTHORIZED | 1155 |
| DECLINED | 58 |
| EXCEPTION_AMBIGUOUS | 14 |
| EXCEPTION_AMOUNT_MISMATCH_FX | 3 |
| EXCEPTION_AMOUNT_MISMATCH_TIP | 19 |
| EXCEPTION_LATE_INCREMENT | 1 |
| PRESENTED | 826 |
| REVERSED | 89 |
| SETTLED | 329 |

## Matching

| regla | n |
|---|---|
| ambiguous | 13 |
| heuristic | 68 |
| none | 4 |
| reference | 1110 |

## Excepciones

| tipo | total | abiertas | monto en riesgo abierto (USD) |
|---|---|---|---|
| AMBIGUOUS | 13 | 13 | 222.21 |
| AMOUNT_MISMATCH_FX | 3 | 3 | 0.02 |
| AMOUNT_MISMATCH_TIP | 19 | 19 | 34.99 |
| CROSS_REGION_DUPLICATE_EVENT | 24 | 0 | 0.00 |
| LATE_INCREMENT | 1 | 0 | 0.00 |
| ORPHAN_PRESENTMENT | 4 | 4 | 101.72 |
| REVERSAL_WITHOUT_AUTH | 5 | 5 | 11.57 |

## Top 10 por monto en riesgo (44 propuestas en pendiente_humano)

| excepción | tipo | entidad | USD | antigüedad (d) | acción sugerida |
|---|---|---|---|---|---|
| EX-df8119b9212cf8 | ORPHAN_PRESENTMENT | d10697ff-44d | 42.70 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-6c9be77aaf3ae7 | AMBIGUOUS | 6cdc4fc2-e46 | 36.92 | 0 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-cb6f9103e1d109 | AMBIGUOUS | 6c695837-634 | 36.92 | 0 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-0c24209f267784 | AMBIGUOUS | a70cedcd-031 | 30.10 | 0 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-5f61758ca2495a | ORPHAN_PRESENTMENT | 7f3ce15a-429 | 29.64 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-a3f19dea503ca1 | AMBIGUOUS | 7400dd40-76f | 28.96 | 0 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-91501a3428961f | AMBIGUOUS | 9c347fe4-c02 | 21.08 | 0 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-a66be74ed156b6 | AMBIGUOUS | f0b3ed1a-17e | 21.08 | 0 | Elegir a mano la autorización entre los candidatos: el conciliador no asigna si hay más de una lectura posible. |
| EX-4d119da4608d63 | ORPHAN_PRESENTMENT | b3357389-761 | 15.25 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
| EX-6709186469acf6 | ORPHAN_PRESENTMENT | 32e8e1ab-a86 | 14.13 | 0 | Disputar con la red / pedir contracargo: presentación sin autorización. |
