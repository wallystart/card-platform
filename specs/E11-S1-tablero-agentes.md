# E11-S1 Tablero de agentes

## Por qué
"Agentes con nombre en el organigrama": el tablero muestra si trabajan, duermen o están trabados, y cuánto producen.

## Qué
- Streamlit `apps/board`: una tarjeta por agente con estado vivo, tarea actual, tareas completadas hoy y en los últimos
  7 días, y costo.
- Tasa de PASS del Juez al primer intento, timeline tipo Gantt y la cola de `pendiente_humano`, con decisión solo
  humana.

## Criterios
- **AC-1** Dado el ledger de una semana, cuando calculo las tarjetas, entonces hay una por agente con estado vivo,
  completadas y costo, y la tasa de PASS al primer intento sale de `verifications`.
- **AC-2** Dado el ledger, cuando renderizo la app (AppTest), entonces no hay excepciones de Python y se ven las métricas
  y la cola de `pendiente_humano`.

## Fuera de alcance
- Autenticación de usuarios en el tablero.
