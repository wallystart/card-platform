# E8-S3 Runtime y gateway de modelos

## Por qué
Los agentes deciden y redactan; las herramientas deterministas hacen el trabajo; toda llamada a modelo se mide.

## Qué
- Agentes Python con entradas/salidas tipadas que escriben en el ledger. Gateway único: registra modelo, tokens, costo y
  latencia. Sin `ANTHROPIC_API_KEY` → reglas deterministas (costo 0).

## Criterios
- **AC-1** Sin API key, cuando un agente redacta por el gateway, entonces usa el fallback y queda una fila en `costs`
  con modelo `rules` y costo 0.
- **AC-2** Dado un agente cuya herramienta falla, cuando ejecuta su tarea, entonces la tarea queda `failed` con el error
  en `events` y el agente vuelve a ocioso.

## Fuera de alcance
- Llamadas reales al modelo en los tests (costarían plata).
