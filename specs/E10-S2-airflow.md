# E10-S2 Airflow

## Por qué
La ejecución programada de Gilbert era un cron que procesa un día de negocio. Un orquestador da reintentos por tarea,
historial por día de negocio y reproceso de un día sin scripts a mano.

## Qué
- Un DAG de plataforma (`cardplat_daily`) generado desde todos los `domains/*.yaml` (`make domains`):
  ingest → dbt (silver, calidad, una tarea por dominio) → recon (+ gold) → catalog → verify.
- La fecha lógica de Airflow es el día de negocio. El inicio y el fin salen del horizonte sintético.
- Cada tarea corre el paso del agente dueño (`python -m cardplat.agents.step`), que queda en el ledger.
- Reintentos por tarea y callbacks de éxito, reintento y falla que escriben en el ledger. La falla final escala a
  `pendiente_humano`.
- Airflow 3 con LocalExecutor en Gilbert (`infra/gilbert/airflow/`).

## Criterios
- **AC-1** Dado `domains/*.yaml`, cuando genero el DAG, entonces tiene ingest → dbt → recon → catalog → verify en serie,
  una tarea `dbt_<dominio>` por manifiesto con el dueño (`owner`) del manifiesto, reintentos y los tres callbacks; agregar
  un manifiesto agrega su tarea sin tocar código.
- **AC-2** Dado un día de negocio, cuando corro sus pasos en el orden del DAG, entonces silver, gold y conciliación
  quedan con el mismo hash que con `make day` para ese día, y cada paso queda en el ledger como tarea del agente dueño.
- **AC-3** Dado un paso que falla (el Juez da FAIL), cuando corre, entonces sale con código distinto de 0; el callback de
  reintento deja un evento, y el de falla deja un evento y una propuesta en `pendiente_humano`.

## Fuera de alcance
- SLA de Airflow 2 (Airflow 3 lo quitó): el `sla_minutes` del manifiesto es el `execution_timeout` de su tarea.
- CeleryExecutor, triggerer y alertas por email.
