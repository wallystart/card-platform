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
- **AC-2** Dado Gilbert, cuando reviso el crontab y la carpeta del proyecto, entonces está la ejecución programada y el
  ledger tiene días de negocio procesados. El test se saltea si Gilbert no está en la red.

## Fuera de alcance
- systemd timers y alertas por email.

## Preguntas abiertas
- Desde E10-S2 la línea del cron está comentada y Airflow es el scheduler. El test de AC-2 sigue pasando porque busca
  el texto de la línea. ¿AC-2 pide la línea activa o solo presente? Ver `docs/PREGUNTAS_ABIERTAS.md`.
