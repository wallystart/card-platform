# E9-S5 V5 Calidad del conciliador

## Por qué
El conciliador no se califica a sí mismo: lo mide el Juez contra la verdad.

## Qué
- Precisión y recall por tipo contra `_truth`, matriz por tipo en el reporte (TP/FP/FN).

## Criterios
- **AC-1** Dada una excepción verdadera eliminada, cuando corre V5, entonces el recall del tipo baja y da FAIL.

## Fuera de alcance
- Evaluación de severidad o de acción sugerida.
