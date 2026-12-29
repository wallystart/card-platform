# Veredicto del Juez: **PASS**

Generado: 2026-12-29T20:50:59+00:00

| # | chequeo | estado | resumen |
|---|---|---|---|
| V1 | Spec ↔ tests | ✅ PASS | 134 AC de 57 specs con test; 139 tests en verde |
| V2 | Conservación del dinero | ✅ PASS | cierra en 35 (moneda, día) de autorizaciones, 72 de presentaciones y 72 lotes; toda diferencia tiene excepción |
| V3 | Seguridad del dato (PAN/PII) | ✅ PASS | 0 PAN/PII en 3847 objetos (lake fuera de la zona de red, runs, state, ledger) |
| V4 | Idempotencia y reproducibilidad | ✅ PASS | 29 tablas (gold, recon, silver) con hash de contenido idéntico al re-ejecutar |
| V5 | Calidad del conciliador (precisión/recall vs verdad) | ✅ PASS | 12 tipos; precisión mínima 1.000, recall mínimo 1.000; informativos (sin umbral): ambiguous_twin_purchase P=1.000 R=1.000, ambiguous_partial_presentments P=1.000 R=1.000, ambiguous_multi_candidate P=1.000 R=1.000, late_out_of_window P=1.000 R=1.000, fx_tolerance_edge P=1.000 R=0.545, incremental_after_midnight P=1.000 R=1.000; matches equivocados: 0 |
| V6 | Afirmaciones de agentes | ✅ PASS | 155 tareas done, todas con artefactos verificables |
| G1 | Configuraciones de programa válidas contra reglas de mercado | ✅ PASS | 6 programas cumplen tope, KYC, moneda, rail, métrica y cuotas de su mercado |
| G2 | Catálogo completo (owner, descripción, glosario, linaje) | ✅ PASS | 7 activos gold con owner, descripción, glosario y linaje hasta landing |
| G3 | Términos (RB-100): specs con palabras de la columna Not de TERMS.md | ✅ PASS | 0 de 57 specs usan una palabra de la columna Not (36 palabras verificadas, 11 no verificables por texto); informativo, nunca FAIL |

## V1 — Spec ↔ tests

**PASS** · 134 AC de 57 specs con test; 139 tests en verde

```json
{
  "specs": 57,
  "acceptance_criteria": 134,
  "sin_test": [],
  "tests": 139,
  "failed": [],
  "pytest_rc": 0,
  "pytest_tail": [
    "-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html"
  ]
}
```

## V2 — Conservación del dinero

**PASS** · cierra en 35 (moneda, día) de autorizaciones, 72 de presentaciones y 72 lotes; toda diferencia tiene excepción

```json
{
  "dias_moneda_A": 35,
  "dias_moneda_B": 72,
  "lotes": 72,
  "problemas": []
}
```

## V3 — Seguridad del dato (PAN/PII)

**PASS** · 0 PAN/PII en 3847 objetos (lake fuera de la zona de red, runs, state, ledger)

```json
{
  "objetos_escaneados": 3847,
  "hallazgos": []
}
```

## V4 — Idempotencia y reproducibilidad

**PASS** · 29 tablas (gold, recon, silver) con hash de contenido idéntico al re-ejecutar

```json
{
  "tablas": 29,
  "distintas": [],
  "semilla": 42
}
```

## V5 — Calidad del conciliador (precisión/recall vs verdad)

**PASS** · 12 tipos; precisión mínima 1.000, recall mínimo 1.000; informativos (sin umbral): ambiguous_twin_purchase P=1.000 R=1.000, ambiguous_partial_presentments P=1.000 R=1.000, ambiguous_multi_candidate P=1.000 R=1.000, late_out_of_window P=1.000 R=1.000, fx_tolerance_edge P=1.000 R=0.545, incremental_after_midnight P=1.000 R=1.000; matches equivocados: 0

| tipo | verdad | detectadas | TP | FP | FN | precisión | recall |
|---|---|---|---|---|---|---|---|
| MISSING_PRESENTMENT | 39 | 39 | 39 | 0 | 0 | 1.000 | 1.000 |
| ORPHAN_PRESENTMENT | 24 | 24 | 24 | 0 | 0 | 1.000 | 1.000 |
| AMOUNT_MISMATCH_TIP | 114 | 114 | 114 | 0 | 0 | 1.000 | 1.000 |
| AMOUNT_MISMATCH_FX | 19 | 25 | 19 | 0 | 0 | 1.000 | 1.000 |
| DUPLICATE_PRESENTMENT | 23 | 23 | 23 | 0 | 0 | 1.000 | 1.000 |
| LATE_PRESENTMENT | 39 | 39 | 39 | 0 | 0 | 1.000 | 1.000 |
| REVERSAL_WITHOUT_AUTH | 11 | 11 | 11 | 0 | 0 | 1.000 | 1.000 |
| SETTLEMENT_SHORT | 5 | 5 | 5 | 0 | 0 | 1.000 | 1.000 |
| USDC_MISSING | 2 | 2 | 2 | 0 | 0 | 1.000 | 1.000 |
| USDC_AMOUNT_DIFF | 1 | 1 | 1 | 0 | 0 | 1.000 | 1.000 |
| CROSS_REGION_DUPLICATE_EVENT | 75 | 75 | 75 | 0 | 0 | 1.000 | 1.000 |
| SCHEMA_DRIFT | 21 | 21 | 21 | 0 | 0 | 1.000 | 1.000 |
| AMBIGUOUS (ambiguous_twin_purchase) | 30 | 86 | 30 | 0 | 0 | 1.000 | 1.000 |
| AMBIGUOUS (ambiguous_partial_presentments) | 30 | 86 | 30 | 0 | 0 | 1.000 | 1.000 |
| AMBIGUOUS (ambiguous_multi_candidate) | 11 | 86 | 11 | 0 | 0 | 1.000 | 1.000 |
| AMBIGUOUS (late_out_of_window) | 15 | 86 | 15 | 0 | 0 | 1.000 | 1.000 |
| AMOUNT_MISMATCH_FX (fx_tolerance_edge) | 11 | 25 | 6 | 0 | 5 | 1.000 | 0.545 |
| LATE_INCREMENT (incremental_after_midnight) | 1 | 1 | 1 | 0 | 0 | 1.000 | 1.000 |

## V6 — Afirmaciones de agentes

**PASS** · 155 tareas done, todas con artefactos verificables

```json
{
  "tareas_done": 155,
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

**PASS** · 7 activos gold con owner, descripción, glosario y linaje hasta landing

```json
{
  "activos_gold": 7,
  "faltantes": []
}
```

## G3 — Términos (RB-100): specs con palabras de la columna Not de TERMS.md

**PASS** · 0 de 57 specs usan una palabra de la columna Not (36 palabras verificadas, 11 no verificables por texto); informativo, nunca FAIL

```json
{
  "specs": 57,
  "specs_con_palabras_not": 0,
  "detalle": {},
  "palabras_verificadas": 36,
  "no_verificables_por_texto": [
    "\"se concilian\" para un vínculo",
    "agente (solo)",
    "anomalía (para lo que marca el conciliador)",
    "bloqueo (solo)",
    "diferencia (como nombre de la excepción)",
    "día (solo)",
    "excepción (para lo que inyecta el generador)",
    "excepción (para un aviso)",
    "owner (en la prosa)",
    "token (solo)",
    "verificación (sola)"
  ]
}
```
