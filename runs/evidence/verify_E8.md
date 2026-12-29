# Veredicto del Juez: **PASS**

Generado: 2026-12-19T17:20:23+00:00

| # | chequeo | estado | resumen |
|---|---|---|---|
| V1 | Spec ↔ tests | ✅ PASS | 79 AC de 36 specs con test; 80 tests en verde |
| V2 | Conservación del dinero | ✅ PASS | cierra en 35 (moneda, día) de autorizaciones, 61 de presentaciones y 61 lotes; toda diferencia tiene excepción |
| V3 | Seguridad del dato (PAN/PII) | ✅ PASS | 0 PAN/PII en 2564 objetos (lake fuera de la zona de red, runs, state, ledger) |
| V4 | Idempotencia y reproducibilidad | ✅ PASS | 17 tablas (gold, recon, silver) con hash de contenido idéntico al re-ejecutar |
| V5 | Calidad del conciliador (precisión/recall vs verdad) | ✅ PASS | 12 tipos; precisión mínima 1.000, recall mínimo 1.000 |
| V6 | Afirmaciones de agentes | ✅ PASS | 130 tareas done, todas con artefactos verificables |
| G1 | Configuraciones de programa válidas contra reglas de mercado | ✅ PASS | 6 programas cumplen tope, KYC, moneda, rail, métrica y cuotas de su mercado |
| G2 | Catálogo completo (owner, descripción, glosario, linaje) | ⏭️ SKIP | catálogo no generado todavía |

## V1 — Spec ↔ tests

**PASS** · 79 AC de 36 specs con test; 80 tests en verde

```json
{
  "specs": 36,
  "acceptance_criteria": 79,
  "sin_test": [],
  "tests": 80,
  "failed": [],
  "pytest_rc": 0,
  "pytest_tail": [
    "........                                                                 [100%]"
  ]
}
```

## V2 — Conservación del dinero

**PASS** · cierra en 35 (moneda, día) de autorizaciones, 61 de presentaciones y 61 lotes; toda diferencia tiene excepción

```json
{
  "dias_moneda_A": 35,
  "dias_moneda_B": 61,
  "lotes": 61,
  "problemas": []
}
```

## V3 — Seguridad del dato (PAN/PII)

**PASS** · 0 PAN/PII en 2564 objetos (lake fuera de la zona de red, runs, state, ledger)

```json
{
  "objetos_escaneados": 2564,
  "hallazgos": []
}
```

## V4 — Idempotencia y reproducibilidad

**PASS** · 17 tablas (gold, recon, silver) con hash de contenido idéntico al re-ejecutar

```json
{
  "tablas": 17,
  "distintas": [],
  "semilla": 42
}
```

## V5 — Calidad del conciliador (precisión/recall vs verdad)

**PASS** · 12 tipos; precisión mínima 1.000, recall mínimo 1.000

| tipo | verdad | detectadas | TP | FP | FN | precisión | recall |
|---|---|---|---|---|---|---|---|
| AMOUNT_MISMATCH_FX | 21 | 21 | 21 | 0 | 0 | 1.000 | 1.000 |
| AMOUNT_MISMATCH_TIP | 115 | 115 | 115 | 0 | 0 | 1.000 | 1.000 |
| CROSS_REGION_DUPLICATE_EVENT | 69 | 69 | 69 | 0 | 0 | 1.000 | 1.000 |
| DUPLICATE_PRESENTMENT | 23 | 23 | 23 | 0 | 0 | 1.000 | 1.000 |
| LATE_PRESENTMENT | 39 | 39 | 39 | 0 | 0 | 1.000 | 1.000 |
| MISSING_PRESENTMENT | 39 | 39 | 39 | 0 | 0 | 1.000 | 1.000 |
| ORPHAN_PRESENTMENT | 24 | 24 | 24 | 0 | 0 | 1.000 | 1.000 |
| REVERSAL_WITHOUT_AUTH | 11 | 11 | 11 | 0 | 0 | 1.000 | 1.000 |
| SCHEMA_DRIFT | 10 | 10 | 10 | 0 | 0 | 1.000 | 1.000 |
| SETTLEMENT_SHORT | 4 | 4 | 4 | 0 | 0 | 1.000 | 1.000 |
| USDC_AMOUNT_DIFF | 1 | 1 | 1 | 0 | 0 | 1.000 | 1.000 |
| USDC_MISSING | 2 | 2 | 2 | 0 | 0 | 1.000 | 1.000 |

## V6 — Afirmaciones de agentes

**PASS** · 130 tareas done, todas con artefactos verificables

```json
{
  "tareas_done": 130,
  "dijo_que_hizo_y_no_hay_evidencia": []
}
```

## G1 — Configuraciones de programa válidas contra reglas de mercado

**PASS** · 6 programas cumplen tope, KYC, moneda, rail, métrica y cuotas de su mercado

```json
{
  "programas": 6,
  "violaciones": [],
  "bloqueados_pendientes_humano": [
    "QU-AR",
    "QU-BR",
    "QU-CL",
    "QU-CO",
    "QU-MX",
    "QU-PE"
  ]
}
```

## G2 — Catálogo completo (owner, descripción, glosario, linaje)

**SKIP** · catálogo no generado todavía

```json
{}
```
