# E5-S1 Máquina de estados por transacción

## Por qué
Cada transacción guarda en qué etapa está y por qué transiciones llegó ahí.

## Qué
- Estados: `AUTHORIZED → PRESENTED → SETTLED`, `REVERSED`, `DECLINED`, `EXPIRED_AUTH`, `EXCEPTION_<tipo>`,
  `RESOLVED_<cómo>`.
- Transiciones explícitas e historial por transacción.

## Criterios
- **AC-1** Dado `AUTHORIZED`, cuando paso por `PRESENTED` y `SETTLED`, entonces la máquina lo acepta y guarda el historial.
- **AC-2** Dado `SETTLED` o `REVERSED`, cuando intento pasar a `PRESENTED`, entonces lanza transición inválida.
- **AC-3** Dada la conciliación completa, cuando leo `recon_transactions`, entonces todo historial es una cadena de
  transiciones válidas.

## Fuera de alcance
- Contracargos (chargeback) como estado.
