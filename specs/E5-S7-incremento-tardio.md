# E5-S7 Incremento que llega después de la presentación

## Por qué
Un viaje puede cruzar la medianoche: la autorización incremental llega al día siguiente y la presentación del día ya
incluye el incremento. Llamar propina a esa diferencia es una falsa alarma; esperar el incremento no lo es.

## Qué
- El generador deja que el incremento caiga al día siguiente y registra el caso en la verdad
  (`incremental_after_midnight`).
- El conciliador respeta el corte también para los incrementos: un incremento posterior al corte no existe todavía.
- La ventana de espera es por MCC, en `config/increment_windows.yaml`: 4121 espera 1 día; un MCC que no está no espera.
- Si la presentación de un MCC con ventana supera la autorización y no llegó ningún incremento dentro de la ventana, el
  conciliador marca `LATE_INCREMENT` pendiente, sin propuesta.
- Cuando el incremento llega, la excepción queda resuelta (`RESOLVED_LATE_ARRIVAL`). Si no llega dentro de la ventana,
  el conciliador clasifica la diferencia como siempre (propina o sin explicar).

## Criterios
- **AC-1** Dado el caso del 2026-12-03 (semilla 42, 2000 usuarios), cuando concilio con corte 2026-12-03, entonces la
  presentación queda `LATE_INCREMENT` pendiente, sin `AMOUNT_MISMATCH_TIP` y sin propuesta en `pendiente_humano`.
- **AC-2** Dado el mismo caso, cuando concilio con corte 2026-12-04, entonces el emparejamiento es exacto, la excepción
  queda resuelta con `RESOLVED_LATE_ARRIVAL` y el historial pasa por `EXCEPTION_LATE_INCREMENT` y `RESOLVED_LATE_ARRIVAL`.
- **AC-3** Dado el mismo caso sin el incremento, cuando concilio con corte 2026-12-04, entonces la diferencia es una
  excepción de monto (`AMOUNT_MISMATCH_TIP` o `AMOUNT_MISMATCH_UNEXPLAINED`) y no `LATE_INCREMENT`.
- **AC-4** Dada la generación con semilla 42, cuando leo la verdad, entonces el caso está como
  `incremental_after_midnight`, con el incremento al día siguiente de la presentación.

- **AC-5** Dada la configuración, cuando la cargo, entonces 4121 espera 1 día; con una ventana de 0 días para 4121, el
  caso del 2026-12-03 con corte 2026-12-03 es una excepción de monto y no `LATE_INCREMENT`.

## Fuera de alcance
- Varios incrementos por autorización con fechas distintas (el generador produce uno).
