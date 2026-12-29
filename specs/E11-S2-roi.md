# E11-S2 ROI medido por logs

## Por qué
El ROI de los agentes se defiende con logs, no con "horas ahorradas".

## Qué
- Tareas por día, lead time (excepción → resolución; propuesta → decisión), excepciones abiertas por antigüedad y monto,
  retrabajo, costo por tarea y por excepción resuelta, verificaciones por día, antes/después (solo reglas vs agentes).

## Criterios
- **AC-1** Dado el ledger y la conciliación, cuando calculo el ROI, entonces cada métrica sale de una consulta a logs y
  ninguna se llama "horas ahorradas".
- **AC-2** Dados los mismos datos, cuando comparo "solo reglas" vs "con agentes", entonces las excepciones detectadas son
  iguales y las propuestas, resúmenes y verificaciones solo existen con agentes.

## Fuera de alcance
- Valuación monetaria del tiempo de personas.
