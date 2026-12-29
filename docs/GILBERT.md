# Gilbert (mini PC Linux en la red de Julian)

Relevado el 2026-12-19 por SSH.

## Acceso
- `ssh gilbert` ya funcionaba **por clave** (sin contraseña) al iniciar el proyecto: no hizo falta `ssh-copy-id`
  ni usar la contraseña. Se verificó con `ssh -o BatchMode=yes gilbert true`.
- Carpeta del proyecto: `~/card-platform/` (creada). Nada fuera de esa carpeta se toca.

## Recursos
| Recurso | Valor |
|---|---|
| Host / SO | gilbert-server, Ubuntu, kernel 6.8, x86_64 |
| CPU | 12 núcleos |
| RAM | 30 GiB (≈29 GiB disponibles) + 8 GiB swap |
| Disco | 936 GB, 693 GB libres |
| Docker | 29.7.2, Compose v5.5.0 |

## Puertos ocupados (no usar)
22 (ssh), 139/445 (samba), 8000 (paperless), 8095, 8443, 8890, 8891, 11434 (ollama), 55xxx (tailscale).
Contenedores existentes: `paperless-*` (no se tocan).

## Puertos asignados al proyecto
| Servicio | Puerto |
|---|---|
| OpenMetadata UI/API | 8585 |
| OpenMetadata ingestion (Airflow interno) | 8086 |
| Elasticsearch de OpenMetadata | 9201 |
| MySQL de OpenMetadata | 3307 |

## Decisión de servicios
Con 30 GiB de RAM entra OpenMetadata (pide ~6-8 GiB entre server, ES, MySQL e ingestion) sin afectar paperless.
Airflow propio queda opcional (E10-S2). Generación grande (`--scale big`) y la corrida programada (E10-S1) van acá.

## OpenMetadata (E7-S1) — levantado
- Versión 2.1.2 (compose oficial) en `~/card-platform/openmetadata/`, proyecto compose `card-platform-om`.
  Servicios: mysql, elasticsearch, execute-migrate-all, openmetadata-server (sin el contenedor de ingesta/Airflow:
  la metadata se carga por REST).
- Puertos: UI/API `8585` (LAN); MySQL `127.0.0.1:3307`; ES `127.0.0.1:9201/9301`; admin `127.0.0.1:8587`.
  El compose original queda como `docker-compose.orig.yml`.
- Carga: `ssh -L 18585:localhost:8585 gilbert -N &` y `uv run python -m cardplat.catalog.openmetadata` (idempotente).
  Usuario por defecto del quickstart: `admin@open-metadata.org` (cambiar la contraseña si se expone fuera de la LAN).
- MCP: OpenMetadata 2.1 expone su servidor MCP en `http://gilbert:8585/mcp` (requiere un token personal de un usuario
  o bot). Para usarlo desde Claude Code: generar el token en la UI y agregar un servidor HTTP con header
  `Authorization: Bearer <token>` en la config local (no en el repo). Sin Gilbert, el repo trae un MCP propio
  (`.mcp.json` → `cardplat.catalog.mcp_server`) con `buscar_activo`, `impacto_de_cambio`, `definicion_de_metrica`.
- Bajar: `cd ~/card-platform/openmetadata && docker compose -p card-platform-om down` (los volúmenes quedan).

### Reinicios y cortes de luz
- `mysql`, `elasticsearch` y `openmetadata-server` tienen `restart: unless-stopped` (Docker está habilitado al arranque
  con systemd, así que vuelven solos después de un reinicio). `execute-migrate-all` es de una sola ejecución y no tiene
  política. Copia versionada del compose: `infra/gilbert/openmetadata/docker-compose.yml` (trae las contraseñas por
  defecto del quickstart oficial; MySQL solo escucha en 127.0.0.1).
- Historia: en el compose oficial Elasticsearch no tiene `restart`; tras el corte de luz del 2026-12-19 volvieron MySQL y
  el server pero no Elasticsearch (la búsqueda de la UI deja de funcionar aunque la API responda).
- **Arranque manual de Elasticsearch** (si alguna vez no vuelve):
  ```bash
  ssh gilbert
  cd ~/card-platform/openmetadata
  docker compose -p card-platform-om up -d elasticsearch
  docker ps --format "{{.Names}} {{.Status}}" | grep openmetadata   # esperar "(healthy)"
  ```
  Si la búsqueda sigue vacía después de levantarlo, re-cargar el catálogo (idempotente) para reindexar:
  `ssh -L 18585:localhost:8585 gilbert -N &` y `uv run python -m cardplat.catalog.openmetadata`.
- Verificar la política: `docker inspect -f "{{.Name}} {{.HostConfig.RestartPolicy.Name}}" openmetadata_mysql
  openmetadata_elasticsearch openmetadata_server`.
