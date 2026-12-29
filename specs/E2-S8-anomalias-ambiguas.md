# E2-S8 Anomalías ambiguas

## Por qué
Con anomalías limpias el conciliador acierta siempre. Con datos reales lo difícil es lo ambiguo: casos en que los datos
solos no dicen a qué autorización pertenece una presentación.

## Qué
- Cinco tipos con verdad en `lake/_truth/anomalies.parquet`. La columna `detail` tiene los candidatos y la respuesta
  real.
  - `ambiguous_twin_purchase`: dos compras iguales en tarjeta, comercio, monto y día, presentadas sin referencia.
  - `ambiguous_partial_presentments`: una autorización y dos presentaciones parciales que suman su monto.
  - `ambiguous_multi_candidate`: una presentación sin referencia que entra en dos autorizaciones. La otra autorización
    nunca se presenta.
  - `fx_tolerance_edge`: la red usa su propia tasa y factura +1 o +2 unidades mínimas sobre la tasa del día de
    presentación.
  - `late_out_of_window`: una presentación sin referencia que llega 11 a 12 días después, fuera de la ventana de 10.
- `lake/_truth/presentment_links.parquet`: la autorización verdadera de cada presentación. Solo el Juez la lee.

## Criterios
- **AC-1** Dada una semilla, cuando genero, entonces aparecen los cinco tipos y cada caso tiene sus entidades en la verdad
  con la autorización verdadera entre sus candidatos.
- **AC-2** Dados los casos, cuando leo `lake/landing/`, entonces las gemelas son idénticas en tarjeta, comercio, monto y
  día; las parciales suman la autorización; los bordes de FX quedan a 1 y a 2 unidades de la tasa del día de
  presentación.

## Fuera de alcance
- Ambigüedad entre comercios distintos o tarjetas distintas.
