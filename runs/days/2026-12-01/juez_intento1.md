# Veredicto del Juez: **PASS**

Generado: 2026-12-01

| # | chequeo | estado | resumen |
|---|---|---|---|
| V2 | Conservación del dinero | ✅ PASS | cierra en 5 (moneda, día) de autorizaciones, 5 de presentaciones y 5 lotes; toda diferencia tiene excepción |
| V3 | Seguridad del dato (PAN/PII) | ✅ PASS | 0 PAN/PII en 689 objetos (lake fuera de la zona de red, runs, state, ledger) |
| V6 | Afirmaciones de agentes | ✅ PASS | 6 tareas done, todas con artefactos verificables |
| G1 | Configuraciones de programa válidas contra reglas de mercado | ✅ PASS | 6 programas cumplen tope, KYC, moneda, rail, métrica y cuotas de su mercado |
| V5d | Precisión diaria del conciliador (recall se mide al cierre) | ✅ PASS | precisión mínima 1.000 |

## V2 — Conservación del dinero

**PASS** · cierra en 5 (moneda, día) de autorizaciones, 5 de presentaciones y 5 lotes; toda diferencia tiene excepción

```json
{
  "dias_moneda_A": 5,
  "dias_moneda_B": 5,
  "lotes": 5,
  "problemas": []
}
```

## V3 — Seguridad del dato (PAN/PII)

**PASS** · 0 PAN/PII en 689 objetos (lake fuera de la zona de red, runs, state, ledger)

```json
{
  "objetos_escaneados": 689,
  "hallazgos": []
}
```

## V6 — Afirmaciones de agentes

**PASS** · 6 tareas done, todas con artefactos verificables

```json
{
  "tareas_done": 6,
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
      "detected": 2,
      "tp": 2,
      "precision": 1.0
    },
    {
      "type": "AMOUNT_MISMATCH_TIP",
      "detected": 5,
      "tp": 5,
      "precision": 1.0
    },
    {
      "type": "CROSS_REGION_DUPLICATE_EVENT",
      "detected": 11,
      "tp": 11,
      "precision": 1.0
    },
    {
      "type": "LATE_INCREMENT",
      "detected": 1,
      "tp": 1,
      "precision": 1.0
    },
    {
      "type": "REVERSAL_WITHOUT_AUTH",
      "detected": 4,
      "tp": 4,
      "precision": 1.0
    }
  ],
  "min_precision": 1.0
}
```
