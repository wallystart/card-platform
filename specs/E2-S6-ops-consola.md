# E2-S6 Operaciones de consola y call center

## Por qué
Los bloqueos de tarjeta y los ajustes manuales del call center son datos operativos. El pipeline también los ingiere
al lake.

## Qué
- Eventos `card_blocked`, `card_unblocked` y `manual_adjustment`, con `actor` ficticio y motivo.

## Criterios
- **AC-1** Dados los eventos de ops, cuando los leo, entonces cada uno tiene actor y motivo (`reason` en v1,
  `block_reason` en v2) y los ajustes tienen monto entero y moneda.

## Fuera de alcance
- Flujos de aprobación de ajustes (E5 y E8).
