# BACKLOG — Card Platform + Agentic Data Team

Orden = prioridad. Cada historia: spec mínima → tests → código → **ejecución real con evidencia en `runs/`** → tilde.
`[ ]` pendiente · `[x]` hecha · `[~]` parcial (explicar en `docs/BLOQUEOS.md`).
Las historias marcadas **(G)** corren en Gilbert. Las marcadas **(opc)** son opcionales si el tiempo no da.

Estructura objetivo del repo:

```
card-platform-agents/
  CLAUDE.md  BACKLOG.md  Makefile  pyproject.toml
  docs/        CONTEXTO.md DECISIONES.md ESTADO.md BLOQUEOS.md GILBERT.md DEMO.md
  specs/       TEMPLATE.md + una spec por historia
  playbooks/   markets/*.yaml  clients/*.yaml  resolved/  (generado)
  contracts/   events/<evento>/v1.json, v2.json ...
  src/cardplat/
    playbooks/  synth/  ingest/  tokenvault/  recon/  api/  catalog/  agents/  verifier/  metrics/
  dbt/         models/{staging,silver,gold}  tests/  macros/
  lake/        landing/ bronze/ silver/ gold/ _truth/ _dlq/   (gitignored)
  state/       agents.db  runs.db                            (gitignored)
  apps/        console/ (Streamlit operaciones)  board/ (Streamlit agentes + ROI)
  infra/gilbert/  docker-compose.yml (OpenMetadata, Airflow opc)
  .claude/agents/ definiciones de subagentes para la construcción
  runs/        evidencia de ejecuciones y reportes del verificador
  tests/
```

---

## E0 — Base del proyecto

- [x] **E0-S1 Esqueleto y entrada única.** `uv init`, `pyproject.toml`, `Makefile` con `setup test lint run verify demo
  clean`. Ruff + pytest. `.gitignore` para `lake/ state/ runs/*.parquet`.
  AC: `make setup && make test` corre en limpio (aunque haya 1 test trivial).
- [x] **E0-S2 Manifiesto de corrida.** Cada `make run` crea `runs/<run_id>/manifest.json` (run_id, semilla, fecha de
  negocio, git sha, parámetros, duración por etapa, filas por tabla, resultado). Logs JSON estructurados.
  AC: dos corridas con la misma semilla producen manifiestos con iguales conteos.
- [x] **E0-S3 (G) Acceso a Gilbert por clave.** `ssh-keygen` si no hay clave, `ssh-copy-id gilbert` (usando la
  contraseña que Julian dio en el prompt, **sin escribirla en ningún archivo**), verificar `ssh gilbert true` sin
  contraseña. Relevar `nproc`, `free -h`, `df -h`, `docker --version`, `docker compose version`, puertos usados →
  `docs/GILBERT.md`. Crear `~/card-platform/` allá.
  AC: acceso sin contraseña funciona; `docs/GILBERT.md` con recursos y decisión de qué servicios entran.
  Fallback: si Gilbert no responde, seguir todo local y marcar las (G) como `[~]`.

## E1 — Playbooks: mercados y clientes globales

- [x] **E1-S1 Esquema de playbook de mercado.** YAML validado con pydantic. Campos mínimos: `country`, `currency`,
  `local_issuing` (bool; si es false → Global Card USD/USDC), `fx_regime` (`free` | `controlled` con `official_rate`,
  `parallel_spread_pct`, `foreign_purchase_surcharge_pct`), `inflation_monthly_pct`, `installments` (`allowed`,
  `interest_free_common`, `max`), `cost_disclosure_metric` (p. ej. `CFT` | `CAT` | `APR`), `max_rate_cap_pct`
  (nullable), `data_residency`, `settlement` (`local_fiat` | `usd` | `usdc`), `kyc_level_required`.
  Mercados: `AR` (inflación alta, `fx_regime` conmutable), `MX`, `CO`, `BR`, `GLOBAL` (Global Card).
  **Todos los valores son sintéticos** (comentario en cada archivo).
  AC-1 YAML inválido falla con mensaje claro. AC-2 los 5 mercados validan.
- [x] **E1-S2 Esquema de playbook de cliente global.** `client` (QuickBite), `product` (`virtual_credit_card`),
  `pricing_currency`, `pricing_model` (`APR`), `credit_policy` (score mínimo, línea inicial, crecimiento de línea,
  días de gracia), `installments_offer`, `statement_cycle_days`, `collections` (días hasta bloqueo por mora),
  `target_countries`, `kyc_level`.
- [x] **E1-S3 Resolvedor + detector de conflictos.** `resolve(client, market) -> ProgramConfig | Conflicts`.
  Reglas mínimas de conflicto (cada una con código y severidad `block|warn`):
  `FX_PRICING_IN_CONTROLLED_MARKET`, `COST_METRIC_MISMATCH` (convierte APR→métrica local y avisa),
  `RATE_ABOVE_CAP`, `INSTALLMENTS_EXPECTED_INTEREST_FREE`, `KYC_BELOW_MARKET`, `NO_LOCAL_ISSUING_USE_GLOBAL`,
  `CREDIT_LINE_EROSION_BY_INFLATION` (línea nominal fija en mercado con inflación alta → sugiere indexación).
  Salida: `playbooks/resolved/<client>_<country>.yaml` + `conflicts.json`.
  AC-1 AR con `fx_regime=controlled` y pricing USD → conflicto `block`. AC-2 país fuera de emisión local →
  programa sobre GLOBAL con liquidación USDC. AC-3 propiedad (hypothesis): ningún ProgramConfig resuelto viola el
  tope de tasa del mercado.
- [x] **E1-S4 Escenarios.** `scenarios/*.yaml` que cambian parámetros en el tiempo: `ar_cepo_on`, `ar_cepo_off`,
  `ar_devaluation_shock` (salto de 30% de la tasa oficial un día X), `inflation_spike`. El generador (E2) los consume.
  AC: el resolvedor re-corre por escenario y deja un diff de configuraciones.

## E2 — Datos sintéticos con ground truth

- [x] **E2-S1 Entidades.** Usuarios (KYC por nivel), tarjetas (virtual/física, estados), cuentas, líneas de crédito,
  comercios (MCC, país, adquirente). Semilla determinística. Volumen por parámetro (`--users 5000 --days 30` por
  defecto; `--scale big` para Gilbert).
- [x] **E2-S2 Eventos de autorización.** Mensajes tipo ISO 8583 simplificados como JSON: `auth_request`,
  `auth_response` (aprobado/rechazado + motivo), `reversal`, `incremental_auth`. Montos en unidad mínima + moneda de
  transacción, moneda de facturación y FX aplicado. Patrones realistas: horarios pico (almuerzo/cena para delivery),
  compras en QuickBite + resto de comercios, cuotas.
- [x] **E2-S3 Archivos de la red (clearing/presentación).** CSV diario "estilo red" (no el formato real) con
  presentaciones: `presentment_id`, referencia de autorización, monto final (puede diferir: propina, FX del día,
  parcial), fees de intercambio, fecha de presentación (T+0..T+3, algunas tardías), y un segundo CSV de
  **liquidación neta por moneda**. Dejar en `lake/landing/network/` como si llegaran por SFTP.
- [x] **E2-S4 Liquidación USDC simulada.** Ledger "on-chain" mock (`tx_hash`, `block_ts`, monto, wallet, memo con
  referencia de batch) para programas GLOBAL. Algunas confirmaciones con demora.
- [x] **E2-S5 Crédito y cobranza.** Estados de cuenta por ciclo, cuotas, pagos (totales, mínimos, parciales, tarde),
  mora por tramos, bloqueo automático por mora según playbook, eventos de pausa de línea (como el webhook real).
- [x] **E2-S6 Operaciones de consola/call center.** Eventos `card_blocked` / `card_unblocked` / `manual_adjustment`
  con `actor` (agente humano ficticio u "ops-console"), motivo (fraude, pérdida, mora, pedido del usuario).
- [x] **E2-S7 Inyección de anomalías con verdad etiquetada.** Tipos: `missing_presentment`, `orphan_presentment`,
  `amount_mismatch_tip`, `amount_mismatch_fx`, `duplicate_presentment`, `late_presentment`,
  `reversal_without_auth`, `settlement_short`, `usdc_missing`, `usdc_amount_diff`, `cross_region_duplicate_event`
  (mismo event_id desde dos regiones), `schema_drift` (campo nuevo/renombrado en v2). Tasa por tipo configurable.
  Verdad en `lake/_truth/anomalies.parquet` (id, tipo, entidad, día).
  AC-1 misma semilla → mismos archivos (hash). AC-2 los totales de la verdad coinciden con lo inyectado.
  AC-3 ningún archivo fuera de `landing/network/` contiene un PAN que pase Luhn.

## E3 — Contratos, tokenización e ingesta (Bronze)

- [x] **E3-S1 Contratos versionados.** JSON Schema por evento en `contracts/events/<evento>/v1.json`; `v2` para al
  menos un evento con cambio compatible (campo nuevo opcional) y uno **incompatible** (renombre) para probar drift.
  Registro simple (`contracts/registry.yaml`) con owner, dominio y compatibilidad.
- [x] **E3-S2 Token vault.** Servicio local que reemplaza PAN por token estable (HMAC con clave en variable de
  entorno, nunca en repo) + últimos 4 + BIN. Vault separado del lake (`state/vault.db`).
  AC-1 mismo PAN → mismo token. AC-2 desde bronze no se puede recuperar el PAN.
- [x] **E3-S3 Ingesta a Bronze.** Valida contra contrato, tokeniza, agrega metadata (`_ingested_at`, `_source`,
  `_contract_version`, `_run_id`, `_region`), escribe Parquet particionado por fecha de negocio. Lo inválido va a
  `lake/_dlq/` con el motivo. Incremental e idempotente (marca de agua + dedupe por `event_id`).
  AC-1 re-ingestar el mismo día no duplica. AC-2 evento con drift incompatible → DLQ + alerta en ledger para el
  agente de Calidad. AC-3 evento duplicado entre regiones queda una sola vez.
- [x] **E3-S4 (opc) Iceberg.** Escribir Bronze/Silver también como tablas Iceberg con `pyiceberg` + catálogo SQL
  (SQLite local o Postgres en Gilbert). Mostrar time travel de un día.

## E4 — Silver y Gold con dbt

- [x] **E4-S1 Silver.** Modelos por dominio: `transactions` (auth + reversas unificadas con estado),
  `presentments`, `settlements`, `usdc_transfers`, `cards`, `users`, `credit_accounts`, `installments`, `payments`,
  `ops_events`. Tests dbt: unique, not_null, relationships, accepted_values de estados.
- [x] **E4-S2 FX e inflación.** Tabla de tipos de cambio por día y régimen (oficial / paralelo si aplica) y de
  índice de inflación sintético. Montos normalizados a USD y a moneda local **real** (deflactada) para comparar
  meses en AR. AC: un reporte mensual de AR muestra nominal vs real.
- [x] **E4-S3 Gold.** `fct_card_spend_daily`, `fct_credit_portfolio` (saldo, mora por tramo, línea usada),
  `dim_customer` con **una sola definición de cliente activo** (definida en el glosario, implementada en un macro y
  referenciada desde todos los modelos que la usan), `fct_program_kpis` por cliente y país.
  AC-1 hay un test que falla si otro modelo calcula "activo" por su cuenta (busca el patrón en el SQL compilado).
- [x] **E4-S4 Métricas con su SQL y confianza.** `metrics/dictionary.yaml`: nombre, definición de negocio, SQL,
  owner, y **confianza** calculada (no inventada): % de filas que pasaron tests de calidad en las tablas fuente ×
  % de transacciones conciliadas del período. Se muestra junto a cada número en los tableros.

## E5 — Conciliación de 3 vías (el corazón)

- [x] **E5-S1 Máquina de estados por transacción.** Estados: `AUTHORIZED → PRESENTED → SETTLED` + `REVERSED`,
  `EXPIRED_AUTH` (sin presentación en N días), `EXCEPTION_<tipo>`, `RESOLVED_<cómo>`. Transiciones válidas
  explícitas; transición inválida = excepción.
- [x] **E5-S2 Matching auth ↔ presentación.** Por referencia; si no hay, por heurística (tarjeta token + comercio +
  monto con tolerancia + ventana de fechas). Tolerancias por causa: propina (% configurable por MCC), FX (diferencia
  explicada por la tasa del día de presentación). Cada match guarda **por qué matcheó** (regla y score).
- [x] **E5-S3 Matching presentación ↔ liquidación (fiat y USDC).** Sumas por lote/moneda/día contra el CSV de
  liquidación neta; para GLOBAL contra el ledger USDC (por memo de batch; tolerancia de demora de confirmación).
- [x] **E5-S4 Excepciones accionables.** Tabla `recon_exceptions` (tipo, monto en riesgo, antigüedad, evidencia,
  acción sugerida). **Ninguna acción monetaria automática:** las propuestas de ajuste quedan en
  `pendiente_humano` (análogo al endpoint de Adjustments). Reporte diario `runs/<run>/recon_report.md`.
  AC-1 precisión ≥ 0,98 y recall ≥ 0,95 por tipo de anomalía contra `_truth` (medido por el verificador, no por el
  propio conciliador). AC-2 re-correr no cambia resultados. AC-3 una presentación tardía que llega después
  re-concilia sola la excepción anterior (`RESOLVED_LATE_ARRIVAL`).
- [x] **E5-S5 Backfill seguro.** `make replay DAY=YYYY-MM-DD`: reprocesa un día sin duplicar (borrar-y-reescribir
  por partición), con chequeo de totales antes/después y registro en el manifiesto.

## E6 — API de operaciones y consola (call center)

- [x] **E6-S1 API estilo emisor (FastAPI).** Auth simple por token de cliente (simular client-credentials).
  Endpoints: `POST /cards`, `GET /cards/{id}`, `PATCH /cards/{id}` (bloquear/desbloquear con motivo),
  `GET /transactions?user_id&card_id&from&to&status`, `GET /transactions/{id}/reconciliation`,
  `GET /programs/{client}/{country}` (config resuelta del playbook). OpenAPI publicada.
  AC: tests de contrato de la API (status codes, esquema, paginación).
- [x] **E6-S2 Webhooks salientes.** Emite `transaction.processed`, `transaction.reversed`, `credit_line.paused` a
  una URL configurable (un receptor local de prueba), con firma HMAC y reintentos con backoff; log de entregas.
- [x] **E6-S3 Consola de operaciones (Streamlit).** Buscar usuario/tarjeta (solo últimos 4 + token), ver
  transacciones y su estado de conciliación, bloquear/desbloquear con motivo obligatorio, ver excepciones abiertas del
  usuario. Todo bloqueo deja **auditoría** (quién, cuándo, por qué) y vuelve al pipeline como `ops_event`.
  AC: bloquear desde la consola → aparece en Silver en la próxima corrida y la API lo refleja.

## E7 — Catálogo (OpenMetadata + MCP)

- [x] **E7-S1 (G) OpenMetadata en Gilbert.** Docker compose oficial bajo `~/card-platform/openmetadata/`. Si
  Gilbert no tiene recursos (ver `docs/GILBERT.md`; OpenMetadata pide varios GB de RAM), **fallback**: catálogo
  propio en JSON + página estática HTML generada (mismo modelo: activos, owners, dominios, glosario, linaje).
- [x] **E7-S2 Carga de metadata.** Dominios (Transacciones, Fraude, Lending, Operaciones, Conciliación), owners
  (pueden ser los agentes con nombre + "Julian"), descripciones, glosario (`cliente activo`, `presentación`,
  `liquidación`, `conciliado`, `monto en riesgo`, `CFT/APR`…), linaje desde el `manifest.json` de dbt + ingesta
  (landing → bronze → silver → gold), tags de clasificación (`PII`, `tokenizado`, `financiero`).
  AC: todo modelo Gold tiene owner, descripción, término de glosario y linaje hasta landing.
- [x] **E7-S3 Análisis de impacto.** `make impact COL=silver.transactions.amount_minor` → lista de modelos, métricas
  y tableros afectados (desde el linaje). Es la pregunta "si cambio esto, ¿qué rompo?".
- [x] **E7-S4 (opc) MCP del catálogo.** Si la versión de OpenMetadata trae servidor MCP, configurarlo; si no, un
  servidor MCP mínimo propio con 3 herramientas: `buscar_activo`, `impacto_de_cambio`, `definicion_de_metrica`.
  Los agentes Catalogador y Analista lo usan.

## E8 — Equipo de agentes con nombre y rol

Roles (cada uno con **Agent Card** JSON en `src/cardplat/agents/cards/`: nombre, rol, capacidades, entradas,
salidas, herramientas permitidas, límites):

| Nombre | Rol | Hace | Nunca hace |
|---|---|---|---|
| **Atlas** | Orquestador | Arma el plan del día, despacha tareas, re-planifica si el verificador falla | Escribe datos |
| **Aduana** | Playbooks | Resuelve playbooks, explica conflictos en lenguaje de negocio | Aprueba un conflicto `block` |
| **Forja** | Ingeniero de datos | Corre ingesta/dbt, propone fixes de código como PR/diff | Mergea sin verificador |
| **Lupa** | Calidad | Revisa DLQ, drift, tests fallidos; clasifica y propone corrección | Corrige datos de plata |
| **Balanza** | Conciliador | Corre la conciliación, prioriza excepciones por monto en riesgo, redacta propuesta de ajuste | Ejecuta ajustes |
| **Mapa** | Catalogador | Mantiene catálogo, glosario, linaje; detecta activos sin owner | Cambia definiciones sin aprobación |
| **Brújula** | Analista | Responde preguntas con SQL + confianza; arma el resumen diario | Inventa un número sin SQL |
| **Juez** | Verificador | V1–V6 + gobierno; PASS/FAIL con evidencia | Arregla nada |

- [x] **E8-S1 Ledger de agentes (SQLite).** Tablas: `agents` (card), `tasks` (id, agente, historia/run, estado
  `queued|running|done|failed|blocked|pendiente_humano`, inicio, fin, artefactos declarados), `heartbeats` (agente,
  ts, estado, tarea actual), `events` (log estructurado), `costs` (tokens in/out, costo USD estimado, cómputo en
  segundos), `verifications`.
- [x] **E8-S2 Estado vivo de cada agente.** Regla explícita y testeada: `trabajando` (heartbeat < 60 s con tarea
  `running`), `ocioso` (heartbeat reciente sin tarea), `dormido` (sin heartbeat > 5 min pero con agenda futura),
  `bloqueado` (tarea en `blocked`/`pendiente_humano`), `caído` (sin heartbeat y con tarea `running` vieja).
- [x] **E8-S3 Runtime.** Python, sin framework pesado. Cada agente = función con entradas/salidas tipadas que
  escribe en el ledger. Las partes deterministas (ingesta, dbt, conciliación) son **herramientas**; el agente
  decide orden, clasifica y redacta. Modo LLM opcional: si existe `ANTHROPIC_API_KEY`, usa el modelo para
  clasificar/redactar (con costo registrado en `costs`); si no, fallback determinista por reglas. **Toda llamada a
  modelo pasa por un único "gateway" interno** (una función) que registra modelo, tokens, costo y latencia —
  como el AI-Gateway de Pomelo.
- [x] **E8-S4 Comunicación A2A-lite.** Los agentes no se llaman directo: publican y toman tareas del ledger; se
  descubren por Agent Card en un registro (`agents` table). Mensajes JSON con `from`, `to|role`, `task_id`, `payload`.
- [x] **E8-S5 Subagentes de construcción (Claude Code).** En `.claude/agents/` definir subagentes para construir el
  propio proyecto (p. ej. `forja-builder`, `lupa-tester`, `juez-verifier`) que **también escriben en el mismo
  ledger** (vía un script `scripts/ledger.py log ...`). Así el tablero muestra tanto el trabajo de construcción como
  la operación diaria. Usarlos durante el resto del backlog.
- [x] **E8-S6 Corrida diaria agéntica.** `make day DAY=...`: Atlas planifica → Aduana → Forja (ingesta+dbt) → Lupa →
  Balanza → Mapa → Brújula (resumen) → **Juez**. Si Juez da FAIL: Atlas re-planifica (máx. 2) y si sigue → escala.
  AC-1 una corrida de 7 días seguidos deja ledger completo y resumen diario por día. AC-2 una anomalía de plata
  nunca termina `done` sin pasar por `pendiente_humano`.

## E9 — Verificador (Juez)

- [x] **E9-S1 V1 Spec↔tests.** Parsea `specs/*.md`, extrae `AC-n`, busca tests `test_<id>_ac<n>`, corre pytest;
  falla si hay AC sin test o test rojo.
- [x] **E9-S2 V2 Conservación del dinero.** Ecuaciones por moneda y día (ver `docs/CONTEXTO.md` §4); diferencias
  deben estar explicadas por excepciones abiertas o resueltas con causa.
- [x] **E9-S3 V3 Seguridad del dato.** Escaneo Luhn + regex de PAN/email/documento en `lake/`, `runs/`, logs y
  outputs de agentes. Cero tolerancia.
- [x] **E9-S4 V4 Idempotencia.** Re-ejecuta un día con la misma semilla en un directorio temporal y compara hashes
  de Gold y de `recon_exceptions`.
- [x] **E9-S5 V5 Calidad del conciliador.** Precisión/recall por tipo contra `_truth`; matriz de confusión en el
  reporte.
- [x] **E9-S6 V6 Afirmaciones de agentes.** Para cada tarea `done`, chequea que los artefactos declarados existan
  (archivo con hash, commit, filas en tabla, test). Lista "dijo que hizo y no hay evidencia".
- [x] **E9-S7 Gobierno.** Catálogo completo (E7-S2 AC) y configs de programa válidas contra reglas de mercado.
- [x] **E9-S8 Reporte.** `runs/verify/<ts>.md` + `.json`: veredicto, chequeo por chequeo, evidencia, links.
  `make verify` devuelve exit code ≠ 0 si FAIL (sirve como gate).

## E10 — Orquestación productiva (Gilbert)

- [x] **E10-S1 (G) Corrida programada.** Simple primero: cron/systemd timer en Gilbert que corre `make day` con la
  fecha de negocio siguiente y sincroniza `runs/` y `state/` de vuelta (rsync).
- [x] **E10-S2 (G, opc) Airflow.** DAG generado **desde configuración** (un YAML por dominio → DAG), como en la
  propuesta de "plataforma como producto". Tareas: ingest → dbt → recon → catalog → verify. Reintentos, SLA,
  callbacks que escriben en el ledger. Hecho: un DAG de plataforma desde todos los manifiestos, en Airflow 3 en
  Gilbert; el SLA pasa a `execution_timeout` (Airflow 3 no tiene SLA).
- [x] **E10-S3 Manifiesto de dominio.** `domains/<dominio>.yaml` → provisiona carpetas del lake, esqueleto dbt,
  entrada de catálogo con owner, tests mínimos y (si E10-S2) el DAG. AC: agregar `domains/fraude.yaml` crea todo sin
  tocar código.

## E11 — Tableros

- [x] **E11-S1 Tablero de agentes (Streamlit `apps/board`).** Tarjeta por agente: estado vivo (trabajando / ocioso /
  dormido / bloqueado / caído), tarea actual, tareas completadas hoy/semana, tasa de PASS del verificador al primer
  intento, costo acumulado. Timeline de tareas (Gantt simple). Cola de `pendiente_humano`.
- [x] **E11-S2 ROI medido por logs (sin "horas ahorradas").** Panel con: tareas completadas por día, lead time
  (excepción → resolución; spec → historia terminada), excepciones abiertas por antigüedad y monto en riesgo,
  retrabajo (tareas reabiertas), costo por tarea y por excepción resuelta, precisión/recall del conciliador en el
  tiempo, comparación **antes/después** (corrida "solo reglas" vs corrida "con agentes" sobre los mismos datos).
- [x] **E11-S3 Tablero de negocio.** KPIs por programa y país con su SQL y su confianza al lado (E4-S4); vista AR
  nominal vs real; estado de conciliación diario; impacto de escenarios (cepo on/off, devaluación).

## E12 — Demo

- [x] **E12-S1 `make demo`.** Desde cero: genera 7 días con escenarios, corre la semana agéntica, levanta API +
  consola + tableros (+ OpenMetadata si está), corre el verificador y abre el reporte. Duración objetivo < 10 min
  en local con escala chica.
- [x] **E12-S2 `docs/DEMO.md`.** Guion de 5 minutos con capturas: (1) playbook de QuickBite en AR con conflicto,
  (2) anomalía de presentación tardía resuelta sola, (3) excepción de plata frenada en `pendiente_humano`, (4)
  bloqueo desde la consola que llega al lake, (5) impacto de un cambio de columna en el catálogo, (6) tablero de
  agentes, (7) verificador en PASS y un FAIL provocado a propósito.
- [x] **E12-S3 `docs/ESTADO.md` final.** Qué está hecho, qué no, decisiones clave (enlace a `DECISIONES.md`),
  qué salió mal (`BLOQUEOS.md`), y qué haría distinto.

---

## Orden sugerido si el tiempo es corto

E0 → E2 (S1–S3, S7) → E3 (S1–S3) → E5 (S1–S4) → E9 (S2, S3, S5, S8) → E8 (S1–S3, S6) → E11-S1 → E1 → E4 → E6 →
E7 → resto. La conciliación con ground truth + verificador + tablero de agentes es el mínimo que ya cuenta la
historia completa.
