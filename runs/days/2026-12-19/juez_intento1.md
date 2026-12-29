# Veredicto del Juez: **PASS**

Generado: 2026-12-19

| # | chequeo | estado | resumen |
|---|---|---|---|
| V2 | Conservación del dinero | ✅ PASS | cierra en 35 (moneda, día) de autorizaciones, 72 de presentaciones y 72 lotes; toda diferencia tiene excepción |
| V3 | Seguridad del dato (PAN/PII) | ✅ PASS | 0 PAN/PII en 3829 objetos (lake fuera de la zona de red, runs, state, ledger) |
| V6 | Afirmaciones de agentes | ✅ PASS | 146 tareas done, todas con artefactos verificables |
| G1 | Configuraciones de programa válidas contra reglas de mercado | ✅ PASS | 6 programas cumplen tope, KYC, moneda, rail, métrica y cuotas de su mercado |
| V5d | Precisión diaria del conciliador (recall se mide al cierre) | ✅ PASS | precisión mínima 1.000 |
| V4 | Idempotencia y reproducibilidad | ✅ PASS | 29 tablas (gold, recon, silver) con hash de contenido idéntico al re-ejecutar |
| V5 | Calidad del conciliador (precisión/recall vs verdad) | ✅ PASS | 12 tipos; precisión mínima 1.000, recall mínimo 1.000; informativos (sin umbral): ambiguous_twin_purchase P=1.000 R=1.000, ambiguous_partial_presentments P=1.000 R=1.000, ambiguous_multi_candidate P=1.000 R=1.000, late_out_of_window P=1.000 R=1.000, fx_tolerance_edge P=1.000 R=0.545, incremental_after_midnight P=1.000 R=1.000; matches equivocados: 0 |
| G2 | Catálogo completo (owner, descripción, glosario, linaje) | ✅ PASS | 7 activos gold con owner, descripción, glosario y linaje hasta landing |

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

**PASS** · 0 PAN/PII en 3829 objetos (lake fuera de la zona de red, runs, state, ledger)

```json
{
  "objetos_escaneados": 3829,
  "hallazgos": []
}
```

## V6 — Afirmaciones de agentes

**PASS** · 146 tareas done, todas con artefactos verificables

```json
{
  "tareas_done": 146,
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

## V5d — Precisión diaria del conciliador (recall se mide al cierre)

**PASS** · precisión mínima 1.000

```json
{
  "pass": true,
  "by_type": [
    {
      "type": "AMBIGUOUS",
      "detected": 86,
      "tp": 86,
      "precision": 1.0
    },
    {
      "type": "AMOUNT_MISMATCH_FX",
      "detected": 25,
      "tp": 25,
      "precision": 1.0
    },
    {
      "type": "AMOUNT_MISMATCH_TIP",
      "detected": 114,
      "tp": 114,
      "precision": 1.0
    },
    {
      "type": "AMOUNT_MISMATCH_UNEXPLAINED",
      "detected": 5,
      "tp": 5,
      "precision": 1.0
    },
    {
      "type": "CROSS_REGION_DUPLICATE_EVENT",
      "detected": 75,
      "tp": 75,
      "precision": 1.0
    },
    {
      "type": "DUPLICATE_PRESENTMENT",
      "detected": 23,
      "tp": 23,
      "precision": 1.0
    },
    {
      "type": "LATE_INCREMENT",
      "detected": 1,
      "tp": 1,
      "precision": 1.0
    },
    {
      "type": "LATE_PRESENTMENT",
      "detected": 39,
      "tp": 39,
      "precision": 1.0
    },
    {
      "type": "MISSING_PRESENTMENT",
      "detected": 39,
      "tp": 39,
      "precision": 1.0
    },
    {
      "type": "ORPHAN_PRESENTMENT",
      "detected": 24,
      "tp": 24,
      "precision": 1.0
    },
    {
      "type": "REVERSAL_WITHOUT_AUTH",
      "detected": 11,
      "tp": 11,
      "precision": 1.0
    },
    {
      "type": "SCHEMA_DRIFT",
      "detected": 21,
      "tp": 21,
      "precision": 1.0
    },
    {
      "type": "SETTLEMENT_SHORT",
      "detected": 5,
      "tp": 5,
      "precision": 1.0
    },
    {
      "type": "USDC_AMOUNT_DIFF",
      "detected": 1,
      "tp": 1,
      "precision": 1.0
    },
    {
      "type": "USDC_MISSING",
      "detected": 2,
      "tp": 2,
      "precision": 1.0
    }
  ],
  "min_precision": 1.0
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

## G2 — Catálogo completo (owner, descripción, glosario, linaje)

**PASS** · 7 activos gold con owner, descripción, glosario y linaje hasta landing

```json
{
  "activos_gold": 7,
  "faltantes": []
}
```
