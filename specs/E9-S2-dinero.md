# E9-S2 V2 Conservación del dinero

## Por qué
La pregunta del CFO: ¿cierra la plata? Cada diferencia está explicada por una excepción.

## Qué
- (A) aprobado − reversado = presentado + pendiente + vencido; vencido = excepciones `MISSING_PRESENTMENT` abiertas.
- (B) presentado = autorizado emparejado + diferencias (cada una con su excepción) + huérfanas + duplicadas.
- (C) liquidado = neto calculado − faltantes + excedentes, por lote. (D) USDC = neto, o hay una excepción.

## Criterios
- **AC-1** Dada una conciliación en la que cada diferencia tiene su excepción, cuando corre V2, entonces PASS.
- **AC-2** Dada una excepción monetaria borrada (diferencia sin explicar), cuando corre V2, entonces FAIL con el lote.

## Fuera de alcance
- Contabilidad de doble partida completa.
