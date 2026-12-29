# E8-S2 Estado vivo de cada agente

## Por qué
El tablero dice, con una regla explícita, si un agente está trabajando, durmiendo o caído.

## Qué
- trabajando: latido de menos de 60 s y una tarea `running`.
- ocioso: latido de menos de 5 min y ninguna tarea `running`.
- dormido: sin latido hace más de 5 min y con agenda futura.
- bloqueado (agente bloqueado): una tarea en `blocked` o `pendiente_humano`.
- caído: una tarea `running` con el último latido de 60 s o más.

## Criterios
- **AC-1** Dados latidos y tareas controlados en el tiempo, cuando calculo el estado, entonces cada uno de los cinco
  estados sale según la regla.

## Fuera de alcance
- Alertas por agente caído.
