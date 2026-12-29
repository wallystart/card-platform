# E3-S4 Iceberg (opcional)

## Por qué
Un formato de tabla abierto con snapshots responde "¿qué sabía el lake al cierre del día X?" sin copias manuales. Es
compatible con la decisión "Delta se queda, con metadata compatible Iceberg".

## Qué
- `bronze.presentments` publicado como tabla Iceberg (`pyiceberg` y catálogo SQL en SQLite), un snapshot por día.

## Criterios
- **AC-1** Dados N días de bronze, cuando publico, entonces hay N snapshots y el total de filas coincide con bronze.
- **AC-2** Dado el snapshot del primer día, cuando hago time travel, entonces veo solo las filas de ese día.

## Fuera de alcance
- Reemplazar el Parquet plano del pipeline por Iceberg.
