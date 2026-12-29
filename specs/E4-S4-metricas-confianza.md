# E4-S4 Métricas con su SQL y confianza

## Por qué
"Docs en las que nadie confía": cada número trae su SQL y una confianza calculada, no inventada.

## Qué
- `metrics/dictionary.yaml`: nombre, definición, SQL, dueño (`owner`) y tablas fuente.
- Confianza = % de filas que pasan los tests de calidad en las tablas fuente × % de transacciones conciliadas.

## Criterios
- **AC-1** Dado el diccionario, cuando calculo las métricas, entonces cada una tiene valor, SQL, dueño y confianza entre 0
  y 1 igual a calidad × conciliación.
- **AC-2** Dado un test de calidad con filas fallidas en una tabla fuente, cuando recalculo, entonces la confianza de las
  métricas que usan esa tabla fuente baja.

## Fuera de alcance
- Intervalos estadísticos de confianza.
