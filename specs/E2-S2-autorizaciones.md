# E2-S2 Eventos de autorización

## Por qué
El autorizador es la primera fuente de verdad de una transacción. La presentación y la liquidación se concilian contra
la autorización.

## Qué
- Eventos JSON con formato ISO 8583 simplificado: `auth_request`, `auth_response`, `reversal`, `incremental_auth`.
- Montos en unidad mínima, moneda de transacción y de facturación, y FX aplicado. Picos de almuerzo y cena. Cuotas.
- Un JSONL por día y región (`landing/internal/events/date=…/region=…`).

## Criterios
- **AC-1** Dado un día generado, cuando leo los eventos, entonces todo `auth_request` tiene su `auth_response` con el
  mismo `auth_id` y los montos son enteros.
- **AC-2** Dados los `auth_request`, cuando agrupo por hora, entonces 12:00 a 13:59 y 20:00 a 21:59 tienen más eventos
  que 07:00 a 08:59 (patrón de delivery).

## Fuera de alcance
- Formato ISO 8583 real (bitmaps, campos binarios).
