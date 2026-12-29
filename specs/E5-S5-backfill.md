# E5-S5 Backfill seguro

## Por qué
Reprocesar un día (archivo corregido, bug) no puede duplicar ni mover plata de otros días.

## Qué
- `make replay DAY=YYYY-MM-DD`: re-ingesta por partición (borrar-y-reescribir), reconstruye silver, re-concilia,
  compara totales antes/después y deja manifiesto.

## Criterios
- **AC-1** Dado un día ya procesado, cuando hago replay, entonces los totales del día y la cantidad de excepciones son
  iguales antes y después y el manifiesto lo registra con `result=ok`.

## Fuera de alcance
- Replay de rangos de varios días en paralelo.
