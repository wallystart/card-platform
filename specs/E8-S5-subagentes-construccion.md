# E8-S5 Subagentes de construcción

## Por qué
El tablero muestra también el trabajo de construir el proyecto, no solo la operación diaria.

## Qué
- `.claude/agents/` con los subagentes de construcción `forja-builder`, `lupa-tester` y `juez-verifier`. Los tres
  registran en el mismo ledger con `scripts/ledger.py log`.

## Criterios
- **AC-1** Dados los subagentes de construcción, cuando leo sus definiciones, entonces cada una pide registrar su
  trabajo con `scripts/ledger.py`.
- **AC-2** Dado `scripts/ledger.py log ... --artifact file:x`, cuando corre, entonces hay una tarea con origen
  `construccion`, estado y artefacto con hash en el ledger.

## Fuera de alcance
- Orquestar los subagentes de construcción automáticamente.
