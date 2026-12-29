# Lupa — clasificación de calidad 2026-12-03

| motivo | n |
|---|---|
| schema_drift_incompatible | 1 |

## Drift en `ops_event` v2 (1 eventos)
Campos inesperados: ['block_reason'].

Propuesta (requiere aprobación; Lupa no corrige datos):
```diff
--- contracts/registry.yaml
+++ contracts/registry.yaml
-      v2: {accepted: false, compatibility: breaking, ...}
+      # opción A: mapear block_reason → reason en la ingesta y re-ingerir la DLQ
```
