# E5-S4 Excepciones accionables

## Por qué
Una diferencia sin monto, antigüedad, evidencia y acción sugerida no la resuelve nadie.

## Qué
- `recon_exceptions`: tipo, monto en riesgo (moneda y USD), antigüedad, evidencia, acción sugerida, estado.
- Ninguna acción monetaria automática: propuestas en `pendiente_humano`. Reporte `runs/<run>/recon_report.md`.

## Criterios
- **AC-1** Dada la verdad, cuando el verificador mide, entonces precisión ≥ 0,98 y recall ≥ 0,95 por tipo.
- **AC-2** Dado el mismo silver, cuando re-concilio, entonces las excepciones son idénticas (hash).
- **AC-3** Dada una presentación tardía, cuando concilio antes de que llegue, entonces hay `MISSING_PRESENTMENT`
  abierta; cuando concilio después, la autorización queda `RESOLVED_LATE_ARRIVAL` y no hay `MISSING_PRESENTMENT`.
- **AC-4** Dada cualquier excepción monetaria abierta, cuando la leo, entonces su propuesta está en `pendiente_humano`;
  y el código del conciliador no referencia `_truth`.

## Fuera de alcance
- Ejecutar ajustes (endpoint de Adjustments real).
