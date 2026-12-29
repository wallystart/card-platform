# E2-S8 Anomalías ambiguas

## Por qué
Con anomalías limpias el conciliador acierta siempre. Con datos reales lo difícil es lo ambiguo: casos donde los datos
solos no dicen a qué autorización pertenece una presentación.

## Qué
- Cinco tipos con verdad en `lake/_truth/anomalies.parquet` (columna `detail` con candidatos y respuesta real):
  `ambiguous_twin_purchase` (dos compras iguales: tarjeta, comercio, monto y día, sin referencia),
  `ambiguous_partial_presentments` (una autorización, dos presentaciones parciales que suman su monto),
  `ambiguous_multi_candidate` (una presentación sin referencia que entra en dos autorizaciones; la otra nunca se
  presenta), `fx_tolerance_edge` (la red usa su tasa: +1 o +2 unidades mínimas sobre la tasa del día de presentación)
  y `late_out_of_window` (presentación sin referencia 11-12 días después, fuera de la ventana de 10).
- `lake/_truth/presentment_links.parquet`: la autorización verdadera de cada presentación (solo la lee el Juez).

## Criterios
- **AC-1** Dada una semilla, cuando genero, entonces aparecen los cinco tipos y cada caso tiene sus entidades en la verdad
  con la autorización verdadera entre sus candidatos.
- **AC-2** Dados los casos, cuando miro la landing, entonces las gemelas son idénticas en tarjeta, comercio, monto y día;
  las parciales suman la autorización; los bordes de FX quedan a 1 y a 2 unidades de la tasa del día de presentación.

## Fuera de alcance
- Ambigüedad entre comercios distintos o tarjetas distintas.
