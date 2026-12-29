# E11-S3 Tablero de negocio

## Por qué
El equipo de negocio quiere KPIs por programa y país, con su origen y cuánto confiar en ellos.

## Qué
- KPIs por programa con su SQL y su confianza (E4-S4).
- AR nominal vs real, conciliación diaria e impacto de escenarios (control cambiario on/off, devaluación, inflación) con
  el diff de programas.

## Criterios
- **AC-1** Dado gold y el diccionario, cuando armo los datos del tablero, entonces cada métrica tiene SQL y confianza y
  hay KPIs para los seis programas.
- **AC-2** Dado el escenario de devaluación, cuando lo comparo con base, entonces la tasa oficial de AR salta y el diff
  muestra el cambio de línea; la pestaña Negocio renderiza sin errores.

## Fuera de alcance
- Escenarios definidos desde la UI.
