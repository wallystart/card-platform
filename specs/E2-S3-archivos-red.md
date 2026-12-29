# E2-S3 Archivos de la red (presentación y liquidación)

## Por qué
La red manda lo que el comercio cobra (presentaciones) y lo que la red paga (liquidación). Es la segunda fuente de la
conciliación.

## Qué
- CSV diario de presentaciones con formato propio de la red, en `landing/network/`. Trae PAN de prueba y fecha de
  presentación entre T+0 y T+3. Las tardías siguen la tasa `late_presentment` (0.5% por defecto) y llegan 5 a 8 días
  después.
- CSV diario de liquidación neta por lote y moneda: bruto, comisiones de intercambio y neto.

## Criterios
- **AC-1** Dadas las presentaciones de un lote, cuando las sumo, entonces el bruto y las comisiones de intercambio
  coinciden con el CSV de liquidación, salvo los lotes marcados `settlement_short` en la verdad.
- **AC-2** Dada una presentación normal, cuando la comparo con su autorización, entonces la fecha de presentación está
  entre T+0 y T+3.

## Fuera de alcance
- Formatos reales de Visa y Mastercard (IPM, TC33).
