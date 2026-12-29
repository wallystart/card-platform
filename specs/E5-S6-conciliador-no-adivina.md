# E5-S6 El conciliador no adivina

## Por qué
Un emparejamiento equivocado mueve plata de una autorización a otra sin que nadie lo vea. Si hay más de una lectura
posible, decide una persona.

## Qué
- Emparejamiento en dos pasadas: referencia primero; heurística solo sobre las autorizaciones sin emparejamiento por
  referencia.
- Más de un candidato, presentaciones con montos distintos sobre una autorización, o un candidato solo fuera de la
  ventana: excepción `AMBIGUOUS` con los candidatos, estado `EXCEPTION_AMBIGUOUS` y propuesta en `pendiente_humano`.
- Las autorizaciones candidatas quedan en `EXCEPTION_AMBIGUOUS`, no en `MISSING_PRESENTMENT`.
- Las tolerancias no cambian: propina por MCC, FX de 1 unidad mínima, ventana de 10 días.

## Criterios
- **AC-1** Dadas las anomalías ambiguas, cuando concilio, entonces cada presentación ambigua queda `AMBIGUOUS` con la
  autorización verdadera entre los candidatos, en `pendiente_humano`, y ninguna de sus autorizaciones tiene
  emparejamiento.
- **AC-2** Dado el corte final, cuando cuento los emparejamientos definitivos contra `presentment_links`, entonces
  ninguno es contra la autorización equivocada.
- **AC-3** Dado un borde de FX, cuando concilio, entonces +1 es `AMOUNT_MISMATCH_FX` y +2 es
  `AMOUNT_MISMATCH_UNEXPLAINED`: la tolerancia se aplica tal cual.
- **AC-4** Dadas las ambiguas, cuando corre V2, entonces la plata cierra: las autorizaciones y presentaciones ambiguas
  tienen su excepción.

## Fuera de alcance
- Resolver la ambigüedad (lo hace una persona) y aprender de esas decisiones.
