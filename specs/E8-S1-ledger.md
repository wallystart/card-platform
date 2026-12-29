# E8-S1 Ledger de agentes

## Por qué
Sin un registro común, nadie puede saber qué hizo cada agente, cuánto costó ni si el Juez lo verificó.

## Qué
- SQLite `state/agents.db` con las tablas: `agents` (Agent Card), `tasks`, `heartbeats`, `events`, `costs`,
  `verifications`, `messages`, `schedule`, `proposals`.

## Criterios
- **AC-1** Dado un ledger nuevo, cuando lo abro, entonces existen todas las tablas y los estados de tarea válidos son
  `queued|running|done|failed|blocked|pendiente_humano`; el ledger rechaza otro valor.
- **AC-2** Dada una tarea publicada, tomada y terminada, cuando la leo, entonces tiene inicio, fin y artefactos.

## Fuera de alcance
- Ledger distribuido (un SQLite alcanza).
