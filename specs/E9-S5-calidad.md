# E9-S5 V5 Calidad del conciliador

## Por qué
El conciliador no se califica a sí mismo: lo mide el Juez contra la verdad.

## Qué
- Precisión y recall por tipo contra `_truth`, matriz por tipo en el reporte (TP/FP/FN) y dónde terminó cada anomalía.
- Los 12 tipos de E2-S7 tienen umbral; los ambiguos de E2-S8 se reportan con su número real, sin umbral.
- Emparejamientos definitivos contra la autorización equivocada, con `presentment_links.parquet`. Uno solo da FAIL.

## Criterios
- **AC-1** Dada una excepción verdadera eliminada, cuando corre V5, entonces el recall del tipo baja y da FAIL.
- **AC-2** Dado un emparejamiento cambiado a otra autorización, cuando corre V5, entonces lo cuenta como emparejamiento
  equivocado.
- **AC-3** Dada una excepción `AMBIGUOUS`, cuando corre la precisión diaria, entonces es falsa alarma solo si la
  autorización verdadera no está entre sus candidatos.
- **AC-4** Dado un emparejamiento definitivo contra la autorización equivocada, cuando corre V5, entonces da FAIL; el
  recall de los tipos ambiguos no cambia el veredicto.

## Fuera de alcance
- Evaluación de severidad o de acción sugerida.
