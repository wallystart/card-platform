# E0-S2 Manifiesto de corrida

## Por qué
Sin un registro de cada corrida (semilla, versión, filas, tiempos) no se puede probar reproducibilidad ni auditar.

## Qué
- Cada `make run` escribe `runs/<run_id>/manifest.json` con run_id, semilla, fecha de negocio, git sha,
  parámetros, duración por etapa, filas por tabla y resultado.
- Logs JSON estructurados (una línea por evento).

## Criterios
- **AC-1** Dadas dos corridas con la misma semilla y parámetros, cuando comparo sus manifiestos, entonces los
  conteos de filas por tabla son iguales.
- **AC-2** Dada una corrida, cuando leo el manifiesto, entonces tiene todos los campos y una duración por etapa.
- **AC-3** Dado un log del pipeline, cuando lo parseo, entonces cada línea es JSON válido.

## Fuera de alcance
- Checkpoint/resume de corridas a medias.
