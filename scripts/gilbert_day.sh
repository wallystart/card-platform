#!/usr/bin/env bash
# Corrida programada en Gilbert (E10-S1): procesa el próximo día de negocio con el equipo de agentes.
# La instala `make gilbert-deploy` en el crontab del usuario (sin sudo). Log: runs/gilbert_cron.log
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$PATH"
exec 9>state/.cron.lock
flock -n 9 || { echo "$(date -Is) corrida anterior en curso, salteo"; exit 0; }
DAY=$(uv run --quiet python -m cardplat.ops.next_day)
if [ "$DAY" = "DONE" ]; then
  echo "$(date -Is) horizonte completo; verificación final"
  [ -f state/.final_verify_done ] || { uv run --quiet python -m cardplat.verifier.cli && touch state/.final_verify_done; }
  exit 0
fi
echo "$(date -Is) día de negocio $DAY"
uv run --quiet python -m cardplat.agents.day --day "$DAY"
