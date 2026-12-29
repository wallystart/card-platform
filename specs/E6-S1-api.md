# E6-S1 API estilo emisor

## Por qué
Los clientes (y el call center) operan tarjetas y consultan transacciones por API, como en un emisor real.

## Qué
- FastAPI con token tipo client-credentials. `POST /cards`, `GET/PATCH /cards/{id}` (bloqueo con motivo),
  `GET /transactions` (filtros + paginación), `GET /transactions/{id}/reconciliation`, `GET /programs/{client}/{country}`.
  OpenAPI publicada (`docs/openapi.json`).

## Criterios
- **AC-1** Dadas credenciales válidas, cuando pido token y llamo endpoints, entonces responden 200/201 con el esquema; sin
  token 401, credenciales malas 401, recurso inexistente 404, bloqueo sin motivo 422.
- **AC-2** Dada una búsqueda de transacciones, cuando pagino, entonces `total`, `page` y `next_page` son consistentes y no
  se repiten ítems entre páginas.
- **AC-3** Dada la app, cuando leo la OpenAPI, entonces están todos los endpoints.

## Fuera de alcance
- OAuth2 real con proveedor de identidad.
