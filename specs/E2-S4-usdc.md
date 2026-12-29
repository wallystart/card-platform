# E2-S4 Liquidación USDC simulada

## Por qué
Global Card liquida en USDC en cadena (on-chain). Es la tercera fuente de la conciliación para los programas GLOBAL.

## Qué
- Ledger simulado por cada lote en USD, con `tx_hash`, `block_ts`, `amount_units` (6 decimales), wallets y memo
  `settlement:<batch>`.
- 15% de las confirmaciones llegan 1 o 2 días tarde.

## Criterios
- **AC-1** Dado cada lote en USD no marcado `usdc_missing`, cuando busco en el ledger, entonces hay exactamente una
  transferencia con su memo, y su monto es el neto ×10⁴ salvo los `usdc_amount_diff`.

## Fuera de alcance
- Blockchain real, gas, reorganizaciones.
