# E2-S6 Operaciones de consola / call center

## Por qué
Los bloqueos y ajustes manuales del call center son datos operativos que también tienen que llegar al lake.

## Qué
- Eventos `card_blocked`, `card_unblocked`, `manual_adjustment` con `actor` ficticio y motivo.

## Criterios
- **AC-1** Dados los eventos de ops, cuando los leo, entonces cada uno tiene actor y motivo (`reason` en v1,
  `block_reason` en v2) y los ajustes tienen monto entero y moneda.

## Fuera de alcance
- Flujos de aprobación de ajustes (E5/E8).
