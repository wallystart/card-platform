# E5-S2 Emparejamiento autorización ↔ presentación

## Por qué
La red no siempre manda la referencia. El conciliador empareja igual y explica por qué emparejó.

## Qué
- Por referencia: `auth_ref` = `approval_code`.
- Sin referencia, por heurística: tarjeta (token de tarjeta), comercio, monto con tolerancia y ventana de fechas.
- Tolerancias por causa: propina (% por MCC) y FX (tasa del día de presentación).
- Cada emparejamiento guarda su regla y su score.

## Criterios
- **AC-1** Dado cualquier emparejamiento, cuando lo leo, entonces tiene regla y score.
- **AC-2** Dadas presentaciones sin referencia de autorizaciones reales, cuando concilio, entonces tienen un
  emparejamiento por heurística y ninguna queda como huérfana.
- **AC-3** Dada una propina dentro de la tolerancia del MCC, cuando concilio, entonces la excepción es
  `AMOUNT_MISMATCH_TIP`; una diferencia explicada por la tasa del día de presentación es `AMOUNT_MISMATCH_FX`.

## Fuera de alcance
- Resolver presentaciones parciales múltiples por autorización: E5-S6 las marca `AMBIGUOUS`.
