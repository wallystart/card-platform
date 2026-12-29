# E1-S4 Escenarios

## Por qué
Los mercados cambian (control cambiario, devaluación, inflación). La plataforma muestra qué cambia en cada programa.

## Qué
- `scenarios/*.yaml`: `ar_cepo_on`, `ar_cepo_off`, `ar_devaluation_shock`, `inflation_spike`.
- Una serie diaria de FX e inflación por escenario. El generador la usa.

## Criterios
- **AC-1** Dado cada escenario, cuando vuelvo a correr el resolvedor, entonces el resolvedor escribe un diff de
  programas, y los cuatro escenarios (`ar_cepo_on`, `ar_cepo_off`, `ar_devaluation_shock`, `inflation_spike`) tienen al
  menos una diferencia.
- **AC-2** Dado `ar_devaluation_shock`, cuando genero la serie de FX, entonces la tasa oficial de AR salta 29% o más el
  día del shock.
- **AC-3** Dado `ar_cepo_on`, cuando resuelvo antes y después del día 3, entonces aparece
  `FX_PRICING_IN_CONTROLLED_MARKET` solo después.

## Fuera de alcance
- Escenarios encadenados.
