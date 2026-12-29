# E10-S1 Ejecución programada en Gilbert

## Por qué
Producción no depende de que alguien apriete un botón: el equipo de agentes corre solo cada día de negocio.

## Qué
- `make gilbert-deploy` copia el código (sin datos), instala las dependencias con uv y genera datos.
- `make gilbert-cron-on` instala un cron de usuario (sin sudo). El cron corre `scripts/gilbert_day.sh`, que corre
  `cardplat.agents.day` con el próximo día de negocio. Al terminar el horizonte corre la verificación completa.
- `make gilbert-sync` trae `runs/` y el ledger.

## Criterios
- **AC-1** Dada una marca de agua, cuando calculo el próximo día de negocio, entonces es el siguiente dentro del
  horizonte, el inicio si no hay marca, o `DONE` al final.
- **AC-2** Dado Gilbert, cuando reviso la programación, entonces está activa: una línea de cron sin comentar que corre
  `scripts/gilbert_day.sh`, o el DAG `cardplat_daily` de Airflow despausado con el scheduler sano. Además, el ledger tiene
  días de negocio procesados. El test se saltea si Gilbert no está en la red.

## Fuera de alcance
- systemd timers y alertas por email.
