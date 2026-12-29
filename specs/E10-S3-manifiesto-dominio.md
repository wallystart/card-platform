# E10-S3 Manifiesto de dominio

## Por qué
"Plataforma como producto": un equipo nuevo pide un dominio con un archivo, no con un ticket ni con código.

## Qué
- `domains/<dominio>.yaml` crea: carpetas del lake, modelos dbt con schema, tests mínimos y dueño (`owner`), entrada de
  catálogo y su tarea en el DAG de la plataforma (`infra/airflow/dags/cardplat_daily.py`, E10-S2). `make domains`.

## Criterios
- **AC-1** Dado `domains/fraude.yaml`, cuando provisiono, entonces se crean carpeta del lake, modelos dbt, schema con
  tests, entrada de catálogo y su tarea en el DAG de la plataforma, sin tocar código Python.
- **AC-2** Dado el dominio provisionado, cuando corro dbt y el catálogo, entonces sus modelos se construyen y aparecen en
  el catálogo con su dueño y su dominio.

## Fuera de alcance
- Permisos por dominio en el lake.
