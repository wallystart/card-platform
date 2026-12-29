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

## Airflow (E10-S2) — levantado el 2026-12-29

### Recursos antes de instalar
Medido con `free -h`, `docker stats` y `df -h` el 2026-12-29, con OpenMetadata y paperless corriendo:

| Recurso | Valor |
|---|---|
| RAM | 30 GiB; 2,6 GiB usados, 28 GiB disponibles; swap 3,8 de 8 GiB en uso |
| OpenMetadata | ≈1,2 GiB entre server (≈320 MiB), MySQL (≈210 MiB) y Elasticsearch (≈710 MiB) |
| Disco | 678 GB libres |
| CPU | 12 núcleos |
| Puerto 8080 | libre |

Decisión: entra sin problema. Medido con Airflow corriendo el DAG: scheduler ≈1 GiB (incluye la tarea en curso),
api-server ≈280 MiB, dag-processor ≈170 MiB, Postgres ≈50 MiB; 26 GiB siguen disponibles. Imagen propia: 1,49 GB
(slim + driver de Postgres + `uv`; la oficial completa pesa 3,42 GB). El venv de la plataforma dentro de Airflow ocupa
855 MB (`~/card-platform/airflow/cardplat/`).

### Qué corre
- Airflow 3.4.1 en `~/card-platform/airflow/`, proyecto compose `card-platform-airflow`. Copia versionada:
  `infra/gilbert/airflow/` (Dockerfile, `docker-compose.yml`, `env.example`).
- LocalExecutor + Postgres 16. Servicios: `postgres`, `airflow-init` (una sola vez: migra la base y crea el venv),
  `airflow-apiserver` (UI y API en `:8080`, LAN), `airflow-scheduler`, `airflow-dag-processor`. Sin redis, celery,
  workers ni triggerer. Todos menos el init con `restart: unless-stopped`.
- El código se monta desde `~/card-platform/app` **en la misma ruta absoluta** que en el host, así los reportes y el
  ledger coinciden con lo que se corre a mano. La clave del vault (`~/.config/cardplat`) se monta solo lectura: mismos
  tokens que en el host, sin eso V4 no reproduce.
- DAG: `cardplat_daily`, generado desde `domains/*.yaml` (`make domains`). Fecha lógica = fecha de negocio; inicio y fin
  salen de `lake/landing/reference/synth_config.json`. `catchup`, una corrida y una tarea a la vez (comparten el DuckDB
  y el ledger SQLite).
- Usuario de la UI: `admin`; la contraseña la genera Airflow en `~/card-platform/airflow/auth/passwords.json` (no va
  al repo). Secretos JWT y Fernet en `~/card-platform/airflow/.env` (0600), generados por `make gilbert-airflow`.
- En Gilbert no hay `make`: el DAG llama a `uv run python -m cardplat.agents.step`, no a targets del Makefile.

### Operación
```bash
make gilbert-deploy          # código nuevo a ~/card-platform/app (ya no instala el cron)
make gilbert-airflow         # copia infra/gilbert/airflow, genera .env si falta, docker compose up -d --build, apaga el cron
ssh -L 18080:localhost:8080 gilbert -N &   # UI en http://localhost:18080 (o http://gilbert:8080 en la LAN)
make gilbert-airflow-stop    # baja Airflow; volúmenes e historial quedan
```
Reprocesar un día: en la UI, *Clear* sobre el run de esa fecha (los pasos son idempotentes). Nuevo horizonte: generar
datos nuevos en `~/card-platform/app` y Airflow agenda los días al releer el DAG.

### Cron apagado y cómo volver
Airflow es el único scheduler: la línea del cron está **comentada** (no borrada) para no procesar dos veces el mismo
día. Copia del crontab previo: `~/card-platform/backups/crontab-20261229.txt`.
```bash
make gilbert-airflow-stop    # primero bajar Airflow (o pausar el DAG en la UI)
make gilbert-cron-on         # restaura la línea del cron (cada 10 min, scripts/gilbert_day.sh)
make gilbert-cron-off        # la vuelve a comentar
```

### Migración del 2026-12-29 (repo nuevo)
- El cron y los scripts apuntaban a `~/card-platform/app` (copia por rsync, no clon de git), no al repo viejo: no hubo
  rutas que cambiar.
- Hallazgo: el cron había terminado su horizonte el 2026-12-22 y desde entonces corría la verificación final cada
  10 minutos con FAIL (1.382 veces): V1 fallaba porque `test_e0_s3_ac1_ssh_por_clave` hacía `ssh gilbert` desde el
  propio Gilbert. El test ahora se saltea cuando corre en Gilbert.
- La app del cron se movió entera a `~/card-platform/backups/app-cron-20261229/` (lake, ledger y logs, 836 MB) y se
  desplegó el código nuevo en un `~/card-platform/app` limpio, con un horizonte nuevo (semilla 42, 2026-12-01, 19 días)
  que procesó Airflow.
- Resultado: 19 de 19 días en `success` (171 tareas), el Juez diario en PASS los 19 días, cierre completo en PASS y
  `python -m cardplat.verifier.cli` en Gilbert en PASS en los 8 chequeos. Evidencia: `runs/gilbert/airflow/`.

![Airflow en Gilbert](img/airflow.png)
