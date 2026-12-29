# E7-S3 Análisis de impacto

## Por qué
"Si cambio esto, ¿qué rompo?" antes de producción.

## Qué
- `make impact COL=capa.tabla.columna`: los modelos que usan la columna, todo lo que depende de ellos (modelos,
  métricas, tableros) y los dueños a avisar.

## Criterios
- **AC-1** Dada `silver.transactions.final_billing_amount_minor`, cuando calculo el impacto, entonces aparecen el gasto
  diario en gold, la métrica de gasto en USD y el tablero de negocio.
- **AC-2** Dada una columna inexistente, cuando calculo el impacto, entonces devuelve error y sugiere columnas parecidas.

## Fuera de alcance
- Parseo completo de SQL a nivel columna: el análisis usa el SQL de cada modelo y el linaje de tabla.
