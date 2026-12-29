# E8-S2 Estado vivo de cada agente

## Por qué
El tablero tiene que decir, con una regla explícita, si un agente está trabajando, durmiendo o caído.

## Qué
- trabajando: latido < 60 s con tarea `running` · ocioso: latido reciente sin tarea · dormido: sin latido > 5 min con
  agenda futura · bloqueado: tarea en `blocked`/`pendiente_humano` · caído: sin latido y con tarea `running` vieja.

## Criterios
- **AC-1** Dados latidos y tareas controlados en el tiempo, cuando calculo el estado, entonces cada uno de los cinco
  estados sale según la regla.

## Fuera de alcance
- Alertas por agente caído.
