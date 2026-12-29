# Bloqueos

Qué se trabó, qué se probó y cómo se siguió.

## E10-S2 Airflow — resuelto el 2026-12-29
- **Antes:** el DAG se generaba desde configuración pero no corría en un scheduler real. OpenMetadata ya ocupaba RAM
  y el cron cubría el caso.
- **Ahora:** Airflow 3.4.1 corre en Gilbert (LocalExecutor). Con la medición del 2026-12-29 entra con holgura: 28 GiB
  disponibles antes y 26 GiB con el DAG corriendo. Procesó los 19 días del horizonte con el Juez en PASS. Detalle en
  `docs/GILBERT.md`.
