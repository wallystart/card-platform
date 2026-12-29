# Evidencia E2-S8 / E5-S6: anomalías ambiguas y conciliador que no adivina (2026-12-29)

| Archivo | Qué muestra |
|---|---|
| `v5_seed42_2k.json` | V5 con los datos de `make demo` (semilla 42, 2.000 usuarios): por tipo, matriz de confusión, vínculos |
| `v5_seed7_10k.json` | lo mismo a 10.000 usuarios, semilla 7 (`python -m cardplat.cli run --seed 7 --users 10000`) |
| `before_after_seed42_2k.json` | conciliador de `main` (19cca57) contra el actual, mismos datos |
| `before_after_seed7_10k.json` | lo mismo a 10.000 usuarios |

Reproducir: `uv run python scripts/recon_before_after.py --rev 19cca57 [--home DIR]`.

| | semilla 42, 2k | semilla 7, 10k |
|---|---|---|
| matches definitivos equivocados, antes → ahora | 17 → 0 | 82 → 0 |
| ambiguas marcadas `AMBIGUOUS` (con la verdadera entre candidatos) | 86 / 86 | 412 / 412 |
| `fx_tolerance_edge` recall | 0,545 (6/11) | 0,510 (26/51) |
| ambigüedades naturales (no inyectadas) | 0 | 4 (el conciliador anterior las matcheaba mal) |
