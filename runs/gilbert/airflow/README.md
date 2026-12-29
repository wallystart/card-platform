# Evidencia E10-S2: Airflow en Gilbert (2026-12-29)

Horizonte nuevo (semilla 42, 2000 usuarios, 2026-12-01, 19 días) procesado solo por Airflow 3.4.1, con el cron apagado.

| Archivo | Qué muestra |
|---|---|
| `dag_runs.txt` | `airflow dags list-runs cardplat_daily`: 19 runs en `success`, uno por día de negocio |
| `task_states.txt` | estado de cada tarea por run: 171 (19 × 9) en `success` |
| `ledger_summary.json` | ledger de agentes en Gilbert: tareas `E10-S2` por agente, 171 eventos `airflow.success`, 19 verificaciones PASS, 0 escalamientos |
| `days/<día>/juez_intento1.md` | Juez de cada día (19 en PASS); el del 2026-12-19 es el cierre completo (V4, V5, G2) |
| `20261229T153621+0000.md` / `.json` | `python -m cardplat.verifier.cli` en Gilbert después del horizonte: PASS en los 8 chequeos |

Captura de la UI: `docs/img/airflow.png`.
