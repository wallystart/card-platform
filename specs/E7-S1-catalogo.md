# E7-S1 OpenMetadata en Gilbert (+ catálogo propio)

## Por qué
El catálogo es donde el negocio confía en los datos: owners, dominios, glosario y linaje.

## Qué
- OpenMetadata 2.1.2 (compose oficial) en Gilbert bajo `~/card-platform/openmetadata/`, puertos remapeados.
- Catálogo propio con el mismo modelo (JSON + HTML) para trabajar sin Gilbert.

## Criterios
- **AC-1** Dado el lake procesado, cuando corro `make catalog`, entonces se escriben `catalog.json` e `index.html` con
  activos, dominios, owners, glosario y linaje.
- **AC-2** Dado Gilbert en la red, cuando consulto la API de OpenMetadata, entonces responde la versión (se saltea si
  Gilbert no está accesible).

## Fuera de alcance
- Alta disponibilidad de OpenMetadata.
