# E10-S3 Manifiesto de dominio

## Por qué
"Plataforma como producto": un equipo nuevo pide un dominio con un archivo, no con un ticket ni código.

## Qué
- `domains/<dominio>.yaml` → carpetas del lake, modelos dbt + schema con tests mínimos y owner, entrada de catálogo y DAG
  de Airflow generado (`infra/airflow/dags/dominio_<x>.py`). `make domains`.

## Criterios
- **AC-1** Dado `domains/fraude.yaml`, cuando provisiono, entonces se crean carpeta del lake, modelos dbt, schema con
  tests, entrada de catálogo y DAG, sin tocar código Python.
- **AC-2** Dado el dominio provisionado, cuando corro dbt y el catálogo, entonces sus modelos se construyen y aparecen en
  el catálogo con su owner y dominio.

## Fuera de alcance
- Permisos por dominio en el lake.
