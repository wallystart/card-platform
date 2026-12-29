# E4-S2 FX e inflación

## Por qué
En AR, comparar meses en pesos nominales engaña. El tablero muestra nominal, real y USD.

## Qué
- `dim_fx_inflation`: tasa oficial y paralela, brecha, índice y deflactor. Montos en USD y en moneda local real.
- `rpt_ar_nominal_vs_real` por día y por mes.

## Criterios
- **AC-1** Dado el reporte de AR, cuando lo leo, entonces muestra nominal, real y USD por día y por mes, y el real es
  menor al nominal después del primer día.
- **AC-2** Dado el gasto diario, cuando sumo USD por programa, entonces coincide con convertir cada transacción con la
  tasa del día.

## Fuera de alcance
- Índices de inflación reales.
