# E5-S3 Emparejamiento presentación ↔ liquidación (fiat y USDC)

## Por qué
Que la red haya presentado no significa que haya pagado el neto calculado.

## Qué
- Suma por lote, moneda y día contra el CSV de liquidación neta.
- Para GLOBAL, contra el ledger USDC por memo de lote, con tolerancia de demora de confirmación.

## Criterios
- **AC-1** Dado un lote con neto informado menor al calculado, cuando concilio, entonces hay `SETTLEMENT_SHORT` con el
  monto de la diferencia.
- **AC-2** Dado un lote USDC sin transferencia dentro de la tolerancia, cuando concilio, entonces queda
  `AWAITING_USDC_CONFIRMATION` y no `USDC_MISSING`; pasada la tolerancia, `USDC_MISSING`.

## Fuera de alcance
- Conversión USDC↔USD a precio de mercado: el conciliador usa 1:1.
