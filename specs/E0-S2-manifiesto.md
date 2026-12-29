# E0-S2 Manifiesto de ejecución

## Por qué
Sin un registro de cada ejecución (semilla, versión, filas, tiempos), nadie puede probar la reproducibilidad ni auditar
una ejecución.

## Qué
- Cada `make run` escribe `runs/<run_id>/manifest.json` con: `run_id`, semilla, día de negocio, git sha, parámetros,
  duración por etapa, filas por tabla y resultado.
- Logs JSON estructurados: una línea por evento.

## Criterios
- **AC-1** Dadas dos ejecuciones con la misma semilla y parámetros, cuando comparo sus manifiestos, entonces los
  conteos de filas por tabla son iguales.
- **AC-2** Dada una ejecución, cuando leo el manifiesto, entonces tiene todos los campos y una duración por etapa.
- **AC-3** Dado un log del pipeline, cuando lo parseo, entonces cada línea es JSON válido.

## Fuera de alcance
- Retomar una ejecución que quedó a medias (checkpoint).
