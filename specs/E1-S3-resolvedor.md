# E1-S3 Resolvedor + detector de conflictos

## Por qué
El playbook del cliente choca con las reglas de cada mercado; hay que detectarlo antes de emitir una tarjeta.

## Qué
- `resolve(client, market)` → ProgramConfig propuesto (remediado, siempre válido) + conflictos con código y severidad.
- Conflictos `block` dejan el programa en `blocked` (requiere humano). Salida en `playbooks/resolved/`.

## Criterios
- **AC-1** Dado AR con `fx_regime=controlled` y pricing en USD, cuando resuelvo, entonces hay un conflicto
  `FX_PRICING_IN_CONTROLLED_MARKET` con severidad `block` y el programa queda `blocked`.
- **AC-2** Dado un país sin emisión local, cuando resuelvo, entonces el programa corre sobre GLOBAL, factura en USD y
  liquida en USDC.
- **AC-3** Dado cualquier APR y cualquier tope de mercado (hypothesis), cuando resuelvo, entonces el costo divulgado del
  ProgramConfig nunca supera el tope.
- **AC-4** Dado el resolvedor, cuando escribo resultados, entonces existe un YAML por país y `conflicts.json`.

## Fuera de alcance
- Aprobación humana de bloqueos (la registra el ledger en E8).
