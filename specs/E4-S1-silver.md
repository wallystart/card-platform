# E4-S1 Silver con dbt

## Por qué
La conciliación y los tableros necesitan una sola versión limpia y testeada de cada entidad.

## Qué
- Modelos `dbt-duckdb` por dominio, escritos como Parquet en `lake/silver/`:
  - `transactions`: autorizaciones, incrementales y reversas, con estado;
  - `reversals`, `presentments`, `settlements`, `usdc_transfers`;
  - `cards` (estado vigente), `users`, `credit_accounts`, `merchants`, `ops_events`;
  - FX, inflación y programas.
- Tests dbt: `unique`, `not_null`, `relationships`, `accepted_values`.

## Criterios
- **AC-1** Dado bronze, cuando corro `dbt build --select silver`, entonces todos los modelos y tests pasan y existe un
  Parquet por modelo en `lake/silver/`.
- **AC-2** Dado `silver.transactions`, cuando lo comparo con bronze, entonces hay exactamente una fila por `auth_id` y
  las reversadas tienen estado `REVERSED`.

## Fuera de alcance
- `installments` y `payments` (llegan con E2-S5).
