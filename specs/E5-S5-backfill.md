# E5-S5 Backfill seguro

## Por qué
Reprocesar un día (por ejemplo: un archivo corregido o un error) no puede duplicar plata ni mover plata de otros días.

## Qué
- `make replay DAY=YYYY-MM-DD`: vuelve a ingerir por partición (borrar y reescribir), reconstruye silver, vuelve a
  conciliar, compara totales antes y después, y deja manifiesto.

## Criterios
- **AC-1** Dado un día ya procesado, cuando hago replay, entonces los totales del día y la cantidad de excepciones son
  iguales antes y después y el manifiesto lo registra con `result=ok`.

## Fuera de alcance
- Replay de rangos de varios días en paralelo.
