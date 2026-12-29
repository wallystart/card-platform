# Veredicto del Juez: **PASS**

Generado: 2026-12-07

| # | chequeo | estado | resumen |
|---|---|---|---|
| V2 | Conservación del dinero | ✅ PASS | cierra en 35 (moneda, día) de autorizaciones, 35 de presentaciones y 35 lotes; toda diferencia tiene excepción |
| V3 | Seguridad del dato (PAN/PII) | ✅ PASS | 0 PAN/PII en 1741 objetos (lake fuera de la zona de red, runs, state, ledger) |
| V6 | Afirmaciones de agentes | ✅ PASS | 50 tareas done, todas con artefactos verificables |
| G1 | Configuraciones de programa válidas contra reglas de mercado | ✅ PASS | 6 programas cumplen tope, KYC, moneda, rail, métrica y cuotas de su mercado |
| V5d | Precisión diaria del conciliador (recall se mide al cierre) | ✅ PASS | precisión mínima 1.000 |

## V2 — Conservación del dinero

**PASS** · cierra en 35 (moneda, día) de autorizaciones, 35 de presentaciones y 35 lotes; toda diferencia tiene excepción

```json
{
  "dias_moneda_A": 35,
  "dias_moneda_B": 35,
  "lotes": 35,
  "problemas": []
}
```

## V3 — Seguridad del dato (PAN/PII)

**PASS** · 0 PAN/PII en 1741 objetos (lake fuera de la zona de red, runs, state, ledger)

```json
{
  "objetos_escaneados": 1741,
  "hallazgos": []
}
```

## V6 — Afirmaciones de agentes

**PASS** · 50 tareas done, todas con artefactos verificables

```json
{
  "tareas_done": 50,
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
      "detected": 64,
      "tp": 64,
      "precision": 1.0
    },
    {
      "type": "AMOUNT_MISMATCH_FX",
      "detected": 21,
      "tp": 21,
      "precision": 1.0
    },
    {
      "type": "AMOUNT_MISMATCH_TIP",
      "detected": 86,
      "tp": 86,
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
      "detected": 17,
      "tp": 17,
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
      "detected": 4,
      "tp": 4,
      "precision": 1.0
    },
    {
      "type": "MISSING_PRESENTMENT",
      "detected": 26,
      "tp": 26,
      "precision": 1.0
    },
    {
      "type": "ORPHAN_PRESENTMENT",
      "detected": 20,
      "tp": 20,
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
      "detected": 3,
      "tp": 3,
      "precision": 1.0
    }
  ],
  "min_precision": 1.0
}
```
