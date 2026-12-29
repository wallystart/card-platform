# E8-S6 Ejecución diaria agéntica

## Por qué
Es la historia completa: el equipo opera un día de negocio de punta a punta y el Juez cierra.

## Qué
- `make day DAY=…` y `make week`: Atlas planifica → Aduana → Forja → Lupa → Balanza → Mapa → Brújula → Juez.
- Si el Juez da FAIL, Atlas re-planifica (máximo 2 veces) y escala.

## Criterios
- **AC-1** Dada una ejecución de 7 o más días de negocio seguidos, cuando termina, entonces hay tareas de todos los
  agentes, una verificación diaria y un resumen diario por día.
- **AC-2** Dada cualquier excepción monetaria abierta, cuando reviso el ledger, entonces tiene una propuesta en
  `pendiente_humano`, la tarea de Balanza no terminó `done`, y un agente no puede aprobarla.
- **AC-3** Dado un Juez en FAIL persistente, cuando Atlas corre el día, entonces re-planifica 2 veces y escala a
  `pendiente_humano`.

## Fuera de alcance
- Ejecución en paralelo de agentes.
