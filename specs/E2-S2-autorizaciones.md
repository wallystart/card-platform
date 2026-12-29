# E2-S2 Eventos de autorización

## Por qué
El autorizador es la primera fuente de verdad de una transacción; todo lo demás se concilia contra él.

## Qué
- Eventos JSON tipo ISO 8583 simplificado: `auth_request`, `auth_response`, `reversal`, `incremental_auth`.
- Montos en unidad mínima, moneda de transacción y de facturación, FX aplicado; picos de almuerzo/cena; cuotas.
- Un JSONL por día y región (`landing/internal/events/date=…/region=…`).

## Criterios
- **AC-1** Dado un día generado, cuando leo los eventos, entonces todo `auth_request` tiene su `auth_response` con el
  mismo `auth_id` y los montos son enteros.
- **AC-2** Dados los `auth_request`, cuando agrupo por hora, entonces las franjas 12-14 h y 20-22 h concentran más
  eventos que 7-9 h (patrón de delivery).

## Fuera de alcance
- Formato ISO 8583 real (bitmaps, campos binarios).
