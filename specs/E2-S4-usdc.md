# E2-S4 Liquidación USDC simulada

## Por qué
Global Card liquida en USDC on-chain: la tercera pata de la conciliación para programas GLOBAL.

## Qué
- Ledger mock (`tx_hash`, `block_ts`, `amount_units` con 6 decimales, wallets, memo `settlement:<batch>`) por cada lote
  en USD. Algunas confirmaciones llegan 1-2 días tarde.

## Criterios
- **AC-1** Dado cada lote en USD no marcado `usdc_missing`, cuando busco en el ledger, entonces hay exactamente una
  transferencia con su memo, y su monto es el neto ×10⁴ salvo los `usdc_amount_diff`.

## Fuera de alcance
- Blockchain real, gas, reorganizaciones.
