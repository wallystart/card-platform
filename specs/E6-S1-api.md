# E6-S1 API estilo emisor

## Por qué
Los clientes y el call center operan tarjetas y consultan transacciones por API, como en un emisor real.

## Qué
- FastAPI con token de acceso tipo client-credentials.
- Endpoints: `POST /cards`, `GET/PATCH /cards/{id}` (bloqueo de tarjeta con motivo), `GET /transactions` (filtros y
  paginación), `GET /transactions/{id}/reconciliation`, `GET /programs/{client}/{country}`.
- OpenAPI publicada en `docs/openapi.json`.

## Criterios
- **AC-1** Dadas credenciales válidas, cuando pido el token de acceso y llamo endpoints, entonces:
  - los endpoints responden 200 o 201 con el esquema;
  - sin token de acceso, 401; con credenciales malas, 401;
  - con un recurso inexistente, 404; con un bloqueo de tarjeta sin motivo, 422.
- **AC-2** Dada una búsqueda de transacciones, cuando pagino, entonces `total`, `page` y `next_page` son consistentes y
  ningún ítem se repite entre páginas.
- **AC-3** Dada la app, cuando leo la OpenAPI, entonces están todos los endpoints.

## Fuera de alcance
- OAuth2 real con proveedor de identidad.
