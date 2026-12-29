# Bloqueos

Qué se trabó, qué se probó y cómo se siguió.

## E10-S2 Airflow (opcional) — parcial
- **Qué está:** el DAG se genera desde configuración (`domains/<x>.yaml` → `infra/airflow/dags/dominio_<x>.py`) con
  ingest → dbt del dominio → recon → catálogo → verify, reintentos, SLA y callbacks que escriben en el ledger. Se valida
  con stubs (parsea y arma los comandos), no con un scheduler real.
- **Qué no:** no se levantó Airflow en Gilbert. Decisión: es opcional, OpenMetadata ya ocupa ~6 GB y la corrida
  programada simple (cron + `make day`, E10-S1) cubre el caso. Siguiente paso: `docker compose` oficial de Airflow con
  `dags/` montado desde `~/card-platform/app/infra/airflow/dags`.

