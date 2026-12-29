# Veredicto del Juez: **PASS**

Generado: 2026-12-06

| # | chequeo | estado | resumen |
|---|---|---|---|
| V2 | Conservación del dinero | ✅ PASS | cierra en 30 (moneda, día) de autorizaciones, 30 de presentaciones y 30 lotes; toda diferencia tiene excepción |
| V3 | Seguridad del dato (PAN/PII) | ✅ PASS | 0 PAN/PII en 1406 objetos (lake fuera de la zona de red, runs, state, ledger) |
| V6 | Afirmaciones de agentes | ✅ PASS | 43 tareas done, todas con artefactos verificables |
| G1 | Configuraciones de programa válidas contra reglas de mercado | ✅ PASS | 6 programas cumplen tope, KYC, moneda, rail, métrica y cuotas de su mercado |
| V5d | Precisión diaria del conciliador (recall se mide al cierre) | ✅ PASS | precisión mínima 1.000 |

## V2 — Conservación del dinero

**PASS** · cierra en 30 (moneda, día) de autorizaciones, 30 de presentaciones y 30 lotes; toda diferencia tiene excepción

```json
{
  "dias_moneda_A": 30,
  "dias_moneda_B": 30,
  "lotes": 30,
  "problemas": []
}
```

## V3 — Seguridad del dato (PAN/PII)

**PASS** · 0 PAN/PII en 1406 objetos (lake fuera de la zona de red, runs, state, ledger)

```json
{
  "objetos_escaneados": 1406,
  "hallazgos": []
}
```

## V6 — Afirmaciones de agentes

**PASS** · 43 tareas done, todas con artefactos verificables

```json
{
  "tareas_done": 43,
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
      "type": "AMOUNT_MISMATCH_FX",
      "detected": 14,
      "tp": 14,
      "precision": 1.0
    },
    {
      "type": "AMOUNT_MISMATCH_TIP",
      "detected": 83,
      "tp": 83,
      "precision": 1.0
    },
    {
      "type": "CROSS_REGION_DUPLICATE_EVENT",
      "detected": 69,
      "tp": 69,
      "precision": 1.0
    },
    {
      "type": "DUPLICATE_PRESENTMENT",
      "detected": 16,
      "tp": 16,
      "precision": 1.0
    },
    {
      "type": "LATE_PRESENTMENT",
      "detected": 1,
      "tp": 1,
      "precision": 1.0
    },
    {
      "type": "MISSING_PRESENTMENT",
      "detected": 9,
      "tp": 9,
      "precision": 1.0
    },
    {
      "type": "ORPHAN_PRESENTMENT",
      "detected": 14,
      "tp": 14,
      "precision": 1.0
    },
    {
      "type": "REVERSAL_WITHOUT_AUTH",
      "detected": 10,
      "tp": 10,
      "precision": 1.0
    },
    {
      "type": "SCHEMA_DRIFT",
      "detected": 19,
      "tp": 19,
      "precision": 1.0
    },
    {
      "type": "SETTLEMENT_SHORT",
      "detected": 3,
      "tp": 3,
      "precision": 1.0
    }
  ],
  "min_precision": 1.0
}
```
