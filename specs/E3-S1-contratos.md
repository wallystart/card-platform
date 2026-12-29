# E3-S1 Contratos versionados

## Por qué
"No refundar la plomería, refundar el contrato": cada evento publicado tiene dueño, esquema y política de cambios.

## Qué
- Un JSON Schema por evento en `contracts/events/<evento>/vN.json` y por archivo en `contracts/files/`.
- `auth_request` v2 es compatible (campo opcional `wallet_type`). `ops_event` v2 es incompatible
  (`reason` → `block_reason`).
- El registro `contracts/registry.yaml` tiene, por contrato: `owner`, dominio, compatibilidad y si la versión se acepta.

## Criterios
- **AC-1** Dados los eventos generados, cuando los valido, entonces todo evento de una versión aceptada cumple su
  contrato y los de `ops_event` v2 no cumplen v1.
- **AC-2** Dado el registro, cuando lo leo, entonces cada contrato tiene dueño (`owner`) y dominio, y existe al menos una
  versión `backward` y una `breaking`.

## Fuera de alcance
- Registro de esquemas como servicio (Confluent, Glue).
