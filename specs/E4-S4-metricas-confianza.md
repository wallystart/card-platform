# E4-S4 Métricas con su SQL y confianza

## Por qué
"Docs en las que nadie confía": cada número tiene que traer su SQL y una confianza calculada, no inventada.

## Qué
- `metrics/dictionary.yaml` (nombre, definición, SQL, owner, fuentes); confianza = % filas que pasan tests de calidad
  en las fuentes × % transacciones conciliadas.

## Criterios
- **AC-1** Dado el diccionario, cuando calculo las métricas, entonces cada una tiene valor, SQL, owner y confianza entre 0
  y 1 igual a calidad × conciliación.
- **AC-2** Dado un test de calidad con filas fallidas en una fuente, cuando recalculo, entonces la confianza de las
  métricas que usan esa fuente baja.

## Fuera de alcance
- Intervalos estadísticos de confianza.
