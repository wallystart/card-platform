# E8-S4 Comunicación agente a agente (A2A-lite)

## Por qué
Los agentes no se llaman directo: así cada agente se puede reemplazar, auditar y escalar.

## Qué
- Los agentes publican y toman tareas del ledger y se descubren por Agent Card (tabla `agents`).
- Mensajes JSON con `from`, `to|role`, `task_id` y `payload`.

## Criterios
- **AC-1** Dada una tarea publicada para un rol, cuando leo `messages`, entonces hay un mensaje con from, to, role,
  task_id y payload, y el destinatario salió de la Agent Card registrada para ese rol.
- **AC-2** Dadas las Agent Cards, cuando las leo, entonces las ocho tienen nombre, rol, capacidades, entradas, salidas,
  herramientas y límites.

## Fuera de alcance
- Protocolo A2A completo sobre HTTP.
