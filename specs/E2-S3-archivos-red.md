# E2-S3 Archivos de la red (presentación y liquidación)

## Por qué
La red manda lo que realmente se cobra (presentaciones) y lo que se liquida; es la segunda pata de la conciliación.

## Qué
- CSV diario de presentaciones "estilo red" (con PAN de prueba, T+0..T+3, algunas tardías) en `landing/network/`.
- CSV diario de liquidación neta por lote/moneda (bruto, fees de intercambio, neto).

## Criterios
- **AC-1** Dadas las presentaciones de un lote, cuando las sumo, entonces bruto y fees coinciden con el CSV de
  liquidación salvo los lotes marcados `settlement_short` en la verdad.
- **AC-2** Dada una presentación normal, cuando la comparo con su autorización, entonces la fecha de presentación está
  entre T+0 y T+3.

## Fuera de alcance
- Formatos reales de Visa/Mastercard (IPM, TC33).
