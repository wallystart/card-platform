# Demo — 2026-12-29T16:19:52+00:00

Duración total: **240 s**

| paso | segundos | resultado |
|---|---|---|
| 1. playbooks de QuickBite (conflictos por mercado) | 0.1 | AR: ['FX_PRICING_IN_CONTROLLED_MARKET', 'KYC_BELOW_MARKET'] · CO: ['RATE_ABOVE_CAP'] |
| 2. datos sintéticos con verdad | 0.6 | {"users": 2000, "cards": 2000, "merchants": 154, "auths": 8352, "credit_events": 1114, "credit_positions": 14000, "presentments": 7791, "settlement_batches": 72 |
| 3. semana agéntica (horizonte completo, Juez cada día) | 111.4 | {"day": "2026-12-19", "verdict": "PASS", "intentos": 1} |
| 4. dominio fraude por manifiesto | 1.9 | True |
| 5. catálogo + impacto | 0.2 | {"activos": 82, "aristas": 123, "gold": 7, "html": "/Users/julian/Documents/projects/card-platform/state/catalog/index.html"} |
| 6. OpenMetadata (si hay túnel a Gilbert) | 0.1 | OpenMetadata no accesible (catálogo propio activo) |
| 7. bitácora de construcción en el ledger | 0.1 | 3 tareas de construcción |
| 8. bloqueo desde la consola llega al lake | 4.1 | C000010 bloqueada desde consola → día 2026-12-19 → silver (1 absorbido) |
| 9. Juez completo | 121.1 | VEREDICTO: PASS  →  /Users/julian/Documents/projects/card-platform/runs/verify/20261229T161952+0000.md |
| 10. FAIL provocado a propósito | 0.2 | {"exit_code": 1, "report": "/Users/julian/Documents/projects/card-platform/runs/verify/demo_fail_provocado.md"} |
| 11. servicios | 0.0 | {"api": 20495, "receiver": 20496, "board": 20497, "console": 20498} |

Servicios: API http://127.0.0.1:8600/docs · tablero http://127.0.0.1:8501 · consola http://127.0.0.1:8502 · receptor webhooks http://127.0.0.1:8601/received

Reporte del Juez: `runs/verify/latest.md` · FAIL provocado: `runs/verify/demo_fail_provocado.md`
Para detener: `make demo-stop`
