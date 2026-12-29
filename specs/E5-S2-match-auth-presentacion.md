# E5-S2 Matching autorización ↔ presentación

## Por qué
La red no siempre manda la referencia; hay que conciliar igual y explicar por qué se concilió.

## Qué
- Por referencia (`auth_ref` = `approval_code`); si falta, heurística: tarjeta (token) + comercio + monto con
  tolerancia + ventana de fechas. Tolerancias por causa: propina (% por MCC) y FX (tasa del día de presentación).
- Cada match guarda regla y score.

## Criterios
- **AC-1** Dado cualquier match, cuando lo leo, entonces tiene regla y score.
- **AC-2** Dadas presentaciones sin referencia de autorizaciones reales, cuando concilio, entonces se concilian por
  heurística y ninguna queda como huérfana.
- **AC-3** Dada una propina dentro de la tolerancia del MCC, cuando concilio, entonces la excepción es
  `AMOUNT_MISMATCH_TIP`; una diferencia explicada por la tasa del día de presentación es `AMOUNT_MISMATCH_FX`.

## Fuera de alcance
- Presentaciones parciales múltiples por autorización.
