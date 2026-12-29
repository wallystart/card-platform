# E1-S3 Resolvedor y detector de conflictos

## Por qué
El playbook de cliente choca con el playbook de mercado de cada país. El resolvedor detecta el choque antes de emitir una
tarjeta.

## Qué
- `resolve(client, market)` devuelve un `ProgramConfig` propuesto, remediado y siempre válido. También devuelve los
  conflictos, con código y severidad.
- Un conflicto `block` deja el programa en `blocked`: espera la decisión de una persona. La salida va a
  `playbooks/resolved/`.

## Criterios
- **AC-1** Dado AR con `fx_regime=controlled` y precios en USD, cuando resuelvo, entonces hay un conflicto
  `FX_PRICING_IN_CONTROLLED_MARKET` con severidad `block` y el programa queda `blocked`.
- **AC-2** Dado un país sin emisión local, cuando resuelvo, entonces el programa corre sobre GLOBAL, factura en USD y
  liquida en USDC.
- **AC-3** Dado cualquier APR y cualquier tope de mercado (hypothesis), cuando resuelvo, entonces el costo divulgado del
  `ProgramConfig` nunca supera el tope.
- **AC-4** Dado el resolvedor, cuando escribo resultados, entonces existe un YAML por país y `conflicts.json`.

## Fuera de alcance
- La decisión de una persona sobre los conflictos `block` (la registra el ledger en E8).
