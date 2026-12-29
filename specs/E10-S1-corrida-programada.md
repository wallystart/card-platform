# E10-S1 Corrida programada en Gilbert

## Por qué
Producción no depende de que alguien apriete un botón: el equipo de agentes corre solo cada día de negocio.

## Qué
- `make gilbert-deploy`: copia el código (sin datos), instala deps con uv, genera datos e instala un cron de usuario
  (sin sudo) que corre `scripts/gilbert_day.sh` → `cardplat.agents.day` con el próximo día de negocio; al terminar el
  horizonte corre la verificación completa. `make gilbert-sync` trae `runs/` y el ledger.

## Criterios
- **AC-1** Dada una marca de agua, cuando calculo el próximo día, entonces es el siguiente dentro del horizonte, el
  inicio si no hay marca, o `DONE` al final.
- **AC-2** Dado Gilbert, cuando reviso el crontab y la carpeta del proyecto, entonces está la corrida programada y el
  ledger tiene días procesados (se saltea si Gilbert no está en la red).

## Fuera de alcance
- systemd timers y alertas por email.
