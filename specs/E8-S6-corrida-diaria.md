# E8-S6 Corrida diaria agéntica

## Por qué
Es la historia completa: el equipo opera un día de punta a punta y el Juez cierra.

## Qué
- `make day DAY=…` / `make week`: Atlas planifica → Aduana → Forja → Lupa → Balanza → Mapa → Brújula → Juez; si
  FAIL, re-planifica (máx. 2) y escala.

## Criterios
- **AC-1** Dada una corrida de 7 o más días seguidos, cuando termina, entonces hay tareas de todos los agentes,
  una verificación y un resumen diario por día.
- **AC-2** Dada cualquier excepción de plata abierta, cuando reviso el ledger, entonces tiene una propuesta en
  `pendiente_humano`, la tarea de Balanza no terminó `done`, y un agente no puede aprobarla.
- **AC-3** Dado un Juez en FAIL persistente, cuando Atlas corre el día, entonces re-planifica 2 veces y escala a
  `pendiente_humano`.

## Fuera de alcance
- Ejecución en paralelo de agentes.
