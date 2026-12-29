# E2-S7 Inyección de anomalías con verdad etiquetada

## Por qué
Sin verdad conocida, el Juez no puede medir si el conciliador encuentra lo que tiene que encontrar.

## Qué
- 12 tipos de anomalía, con tasa configurable y un mínimo de 2 por tipo. La verdad va a `lake/_truth/anomalies.parquet`.

## Criterios
- **AC-1** Dada la misma semilla, cuando genero dos veces, entonces los archivos son idénticos (hash).
- **AC-2** Dada la verdad, cuando cuento cada tipo directamente en los archivos generados (duplicados entre regiones,
  drift v2, lotes USDC faltantes, presentaciones duplicadas), entonces coincide con lo etiquetado.
- **AC-3** Dado todo el lake generado, cuando lo escaneo con Luhn, entonces ningún archivo fuera de
  `landing/network/` contiene un PAN.
- **AC-4** Dada la verdad, cuando la agrupo por tipo, entonces aparecen los 12 tipos.

## Fuera de alcance
- Anomalías combinadas sobre la misma entidad.
