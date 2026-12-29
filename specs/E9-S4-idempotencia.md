# E9-S4 V4 Idempotencia

## Por qué
Si correr dos veces da distinto, ningún número es confiable.

## Qué
- Re-ejecuta todo con la misma semilla en un directorio temporal y compara hash de contenido de gold, recon y silver.

## Criterios
- **AC-1** Dado el pipeline, cuando V4 re-ejecuta con la misma semilla, entonces todos los hashes coinciden.
- **AC-2** Dado el hash de contenido, cuando cambia el orden de las filas, entonces el hash no cambia.

## Fuera de alcance
- Reproducibilidad entre versiones distintas de librerías.
