# FAIL provocado a propósito

Se borraron las excepciones SETTLEMENT_SHORT de una copia del lake: la plata deja de cerrar y el Juez lo detecta.

# Veredicto del Juez: **FAIL**

Generado: 2026-12-29T15:10:40+00:00

| # | chequeo | estado | resumen |
|---|---|---|---|
| V2 | Conservación del dinero | ❌ FAIL | 4 diferencias de plata sin explicar |

## V2 — Conservación del dinero

**FAIL** · 4 diferencias de plata sin explicar

```json
{
  "dias_moneda_A": 35,
  "dias_moneda_B": 61,
  "lotes": 61,
  "problemas": [
    {
      "ecuacion": "C",
      "lote": "B20261202-USD",
      "esperado": 179559,
      "reportado": 177446,
      "short": 0,
      "over": 0
    },
    {
      "ecuacion": "C",
      "lote": "B20261203-COP",
      "esperado": 1124974108,
      "reportado": 1077533206,
      "short": 0,
      "over": 0
    },
    {
      "ecuacion": "C",
      "lote": "B20261204-USD",
      "esperado": 257372,
      "reportado": 249170,
      "short": 0,
      "over": 0
    },
    {
      "ecuacion": "C",
      "lote": "B20261214-USD",
      "esperado": 1476,
      "reportado": 1454,
      "short": 0,
      "over": 0
    }
  ]
}
```
