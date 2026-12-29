# FAIL provocado a propósito

Se borraron las excepciones SETTLEMENT_SHORT de una copia del lake: la plata deja de cerrar y el Juez lo detecta.

# Veredicto del Juez: **FAIL**

Generado: 2026-12-29T16:19:52+00:00

| # | chequeo | estado | resumen |
|---|---|---|---|
| V2 | Conservación del dinero | ❌ FAIL | 5 diferencias de plata sin explicar |

## V2 — Conservación del dinero

**FAIL** · 5 diferencias de plata sin explicar

```json
{
  "dias_moneda_A": 35,
  "dias_moneda_B": 72,
  "lotes": 72,
  "problemas": [
    {
      "ecuacion": "C",
      "lote": "B20261204-ARS",
      "esperado": 681022441,
      "reportado": 649197913,
      "short": 0,
      "over": 0
    },
    {
      "ecuacion": "C",
      "lote": "B20261204-MXN",
      "esperado": 11169193,
      "reportado": 10960241,
      "short": 0,
      "over": 0
    },
    {
      "ecuacion": "C",
      "lote": "B20261206-ARS",
      "esperado": 757545081,
      "reportado": 737334073,
      "short": 0,
      "over": 0
    },
    {
      "ecuacion": "C",
      "lote": "B20261208-MXN",
      "esperado": 8109019,
      "reportado": 7969351,
      "short": 0,
      "over": 0
    },
    {
      "ecuacion": "C",
      "lote": "B20261208-USD",
      "esperado": 133414,
      "reportado": 127949,
      "short": 0,
      "over": 0
    }
  ]
}
```
