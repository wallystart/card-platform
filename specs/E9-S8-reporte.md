# E9-S8 Reporte y gate

## Por qué
El veredicto del Juez tiene que poder frenar un merge o una ejecución.

## Qué
- `runs/verify/<ts>.md` + `.json` (+ `latest.*`); `make verify` sale ≠ 0 si FAIL.

## Criterios
- **AC-1** Dado un FAIL, cuando corre el CLI, entonces sale con código 1 y escribe el reporte md y json.
- **AC-2** Dado un PASS, cuando corre el CLI, entonces sale con 0.

## Fuera de alcance
- Publicación del reporte fuera del repo.
