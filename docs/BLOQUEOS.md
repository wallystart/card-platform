# Bloqueos

Qué se trabó, qué se probó y cómo se siguió.

## E10-S2 Airflow — resuelto el 2026-12-29
- **Antes:** el DAG se generaba desde configuración pero no corría en un scheduler real. OpenMetadata ya ocupaba RAM
  y el cron cubría el caso.
- **Ahora:** Airflow 3.4.1 corre en Gilbert (LocalExecutor). Con la medición del 2026-12-29 entra con holgura: 28 GiB
  disponibles antes y 26 GiB con el DAG corriendo. Procesó los 19 días del horizonte con el Juez en PASS. Detalle en
  `docs/GILBERT.md`.

## `usdc_missing` no detectable al cierre a escala grande — abierto (2026-12-29)
- **Qué:** con 10.000 usuarios y semilla 7, la verdad etiqueta `usdc_missing` en un lote liquidado el 2026-12-19,
  último día del horizonte. Al corte de ese día el lote está dentro de los 2 días de tolerancia de confirmación USDC:
  el conciliador lo deja `AWAITING_USDC_CONFIRMATION` y V5 da recall 0,5 en ese tipo (FAIL a esa escala).
- **Por qué no se tocó:** es anterior a E5-S6 (el conciliador de `main` hace lo mismo con esos datos) y no lo resuelve
  ninguna tolerancia: es la verdad, no el conciliador. Con la escala por defecto (semilla 42) no pasa.
- **Siguiente paso:** verdad "as-of" (qué anomalías eran detectables al corte), como dice `docs/ESTADO.md`.
