# E1-S4 Escenarios

## Por qué
Los mercados cambian (cepo, devaluación, inflación): la plataforma tiene que mostrar qué cambia en cada programa.

## Qué
- `scenarios/*.yaml`: `ar_cepo_on`, `ar_cepo_off`, `ar_devaluation_shock`, `inflation_spike`.
- Serie diaria de FX e inflación por escenario (la consume el generador).

## Criterios
- **AC-1** Dado cada escenario, cuando re-corro el resolvedor, entonces se escribe un diff de configuraciones y los
  escenarios con cambios reales tienen al menos una diferencia.
- **AC-2** Dado `ar_devaluation_shock`, cuando genero la serie de FX, entonces la tasa oficial de AR salta ≥ 29% el
  día del shock.
- **AC-3** Dado `ar_cepo_on`, cuando resuelvo antes y después del día 3, entonces aparece
  `FX_PRICING_IN_CONTROLLED_MARKET` solo después.

## Fuera de alcance
- Escenarios encadenados.
