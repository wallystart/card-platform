# E9-S4 V4 Idempotencia

## Por qué
Si dos ejecuciones con la misma semilla dan resultados distintos, ningún número es confiable.

## Qué
- V4 vuelve a ejecutar todo con la misma semilla en un directorio temporal y compara el hash de contenido de gold, recon
  y silver.

## Criterios
- **AC-1** Dado el pipeline, cuando V4 vuelve a ejecutar con la misma semilla, entonces todos los hashes coinciden.
- **AC-2** Dado el hash de contenido, cuando cambia el orden de las filas, entonces el hash no cambia.

## Fuera de alcance
- Reproducibilidad entre versiones distintas de librerías.
