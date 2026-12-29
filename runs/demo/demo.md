# Demo — 2026-12-29T16:33:17+00:00

Duración total: **250 s**

| paso | segundos | resultado |
|---|---|---|
| 1. playbooks de QuickBite (conflictos por mercado) | 0.1 | AR: ['FX_PRICING_IN_CONTROLLED_MARKET', 'KYC_BELOW_MARKET'] · CO: ['RATE_ABOVE_CAP'] |
| 2. datos sintéticos con verdad | 0.6 | {"users": 2000, "cards": 2000, "merchants": 154, "auths": 8352, "credit_events": 1114, "credit_positions": 14000, "presentments": 7791, "settlement_batches": 72 |
| 3. semana agéntica (horizonte completo, Juez cada día) | 112.1 | {"day": "2026-12-19", "verdict": "PASS", "intentos": 1} |
| 4. dominio fraude por manifiesto | 2.0 | True |
| 5. catálogo + impacto | 0.2 | {"activos": 82, "aristas": 123, "gold": 7, "html": "/Users/julian/Documents/projects/card-platform/state/catalog/index.html"} |
| 6. OpenMetadata (si hay túnel a Gilbert) | 0.1 | OpenMetadata no accesible (catálogo propio activo) |
| 7. bitácora de construcción en el ledger | 0.2 | 5 tareas de construcción |
| 8. bloqueo desde la consola llega al lake | 4.1 | C000010 bloqueada desde consola → día 2026-12-19 → silver (1 absorbido) |
| 9. Juez completo | 130.4 | VEREDICTO: PASS  →  /Users/julian/Documents/projects/card-platform/runs/verify/20261229T163317+0000.md |
| 10. FAIL provocado a propósito | 0.2 | {"exit_code": 1, "report": "/Users/julian/Documents/projects/card-platform/runs/verify/demo_fail_provocado.md"} |
| 11. servicios | 0.0 | {"api": 21226, "receiver": 21227, "board": 21228, "console": 21229} |

Servicios: API http://127.0.0.1:8600/docs · tablero http://127.0.0.1:8501 · consola http://127.0.0.1:8502 · receptor webhooks http://127.0.0.1:8601/received

Reporte del Juez: `runs/verify/latest.md` · FAIL provocado: `runs/verify/demo_fail_provocado.md`
Para detener: `make demo-stop`
