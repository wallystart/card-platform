# E9-S2 V2 Conservación del dinero

## Por qué
La pregunta del CFO: ¿cierra la plata? Toda diferencia tiene que estar explicada por una excepción.

## Qué
- (A) aprobado − reversado = presentado + pendiente + vencido; vencido = excepciones MISSING abiertas.
- (B) presentado = autorizado conciliado + diferencias (cada una con excepción) + huérfanas + duplicadas.
- (C) liquidado = neto calculado − faltantes + excedentes, por lote; (D) USDC = neto o excepción.

## Criterios
- **AC-1** Dada una conciliación correcta, cuando corre V2, entonces PASS.
- **AC-2** Dada una excepción de plata borrada (diferencia sin explicar), cuando corre V2, entonces FAIL con el lote.

## Fuera de alcance
- Contabilidad de doble partida completa.
