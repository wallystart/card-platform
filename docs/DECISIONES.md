# Decisiones

Una línea por decisión: fecha · decisión · por qué.

- 2026-12-19 · Gilbert ya tenía acceso por clave; no se usó la contraseña · menos superficie, cumple E0-S3.
- 2026-12-19 · Python 3.12 fijado (`.python-version`) · dbt-duckdb y pyarrow tienen ruedas estables; 3.13/3.14 dan menos garantías.
- 2026-12-19 · Orden de trabajo: E0 → E1 → E2 → E3 → E5 → E9 → E8 → E11 → E4 → E6 → E7 → E10 → E12 · E1 es chico y el generador necesita moneda/rail de liquidación de los playbooks; después sigue el "orden corto" del backlog.
- 2026-12-19 · Todo en una rama `build`, commits por historia · el repo arrancó con un solo commit en main; main queda limpio hasta revisar.
- 2026-12-19 · `make run` por defecto 7 días × 2000 usuarios; `--scale big` (50k × 30) para Gilbert · el demo tiene que correr en < 10 min local.
- 2026-12-19 · Contratos de archivos de red (`contracts/files/`) además de eventos · la red también es un productor; tokenizar sin validar sería ciego.
- 2026-12-19 · Clave del vault en `$CARDPLAT_VAULT_KEY` o `~/.config/cardplat/vault.key` (fuera del repo, 0600) · tokens estables entre corridas y directorios temporales (V4) sin secretos en git.
- 2026-12-19 · El vault no guarda el PAN (solo token/BIN/últimos 4/card_id) · no hay caso de detokenización; menos superficie.
- 2026-12-19 · Dedupe por event_id antes de validar contrato · un duplicado entre regiones inválido no debe contarse dos veces en la DLQ.
- 2026-12-19 · E4-S1 (Silver dbt) antes de E5 · la conciliación lee Silver limpio, no Bronze.
- 2026-12-19 · DuckDB reciente: las relaciones no tienen `fetchone()`; usar `fetchall()` · cambio de API de la versión instalada.
- 2026-12-19 · La conciliación es una función pura de silver + fecha de corte (`as_of`) · idempotente por construcción y permite reproducir el estado de cualquier día (presentación tardía → RESOLVED_LATE_ARRIVAL).
- 2026-12-19 · Toda excepción monetaria abierta queda en `pendiente_humano`, incluso las "explicadas" (propina/FX) · regla dura 5; la tolerancia solo clasifica, no aprueba.
- 2026-12-19 · Duplicados entre regiones y drift los detecta la ingesta; la conciliación los publica en la misma tabla de excepciones · una sola cola de trabajo para Lupa/Balanza.
- 2026-12-19 · Presentaciones duplicadas llegan en el archivo del día siguiente · si llegan idénticas el mismo día, nadie (ni humano) puede decir cuál es la copia; así lo hace una red real al re-presentar.
- 2026-12-19 · El escáner de PAN ignora UUIDs (8-4-4-4-12) · grupos solo numéricos unidos por guiones daban falsos positivos de Luhn; un PAN real no tiene esa forma.
- 2026-12-19 · Estado USDC (`usdc_status`) separado del estado del lote · el Juez (V2) detectó en la corrida diaria que un lote con faltante fiat perdía el 'esperando confirmación USDC'; bug real encontrado por el verificador.
- 2026-12-19 · Regex de PAN restringido a formatos reales (contiguo, 4-4-4-x con un separador, Amex 4-6-5) · fechas encadenadas en filas del ledger pasaban Luhn por azar y disparaban V3.
- 2026-12-19 · `make week` recorre el horizonte completo (días de negocio + 12 de cola de red) y verifica completo al cierre; la corrida batch concilia con el mismo corte · V4/V5 al día 7 medirían anomalías que todavía no pueden existir; así V4 además compara incremental vs batch.
- 2026-12-19 · Toda suma monetaria en SQL se castea a bigint · DuckDB suma BIGINT en HUGEINT y lo exporta a Parquet como double; lo detectó el test de cuotas exactas y ahora un test de tipos lo impide en silver/gold/recon.
- 2026-12-19 · Esquemas Arrow explícitos en las tablas de conciliación · el día 1 (sin liquidaciones) las columnas de dinero quedaban tipo NULL; lo detectó el chequeo de enteros de V2.
- 2026-12-19 · Las acciones de operadores (console.jsonl) sobreviven a la regeneración y V4 las reutiliza (--ops-inputs) · son entradas externas, no salen de la semilla; sin esto un bloqueo de consola rompería la reproducibilidad.
- 2026-12-19 · `make replay` reconstruye también gold · V4 detectó que tras un replay gold quedaba viejo (no veía un bloqueo de consola).
- 2026-12-19 · OpenMetadata 2.1.2 en Gilbert sin contenedor de ingesta; carga por REST desde el catálogo propio · menos RAM y una sola fuente de verdad del modelo (catálogo propio → OM).
- 2026-12-19 · MCP propio mínimo por stdio sin SDK · 3 herramientas alcanzan; OM 2.1 trae su MCP en /mcp para cuando haya token.
- 2026-12-19 · Cron de usuario cada 10 min en Gilbert (un día de negocio por corrida) en vez de diario · avanza el horizonte simulado en horas; flock evita solapamientos; sin sudo.
- 2026-12-19 · PAN únicos por tarjeta en el generador · la corrida a escala grande en Gilbert (50k) tuvo 4 colisiones y duplicó presentaciones (lo frenó el test unique de dbt).
- 2026-12-19 · Los agentes declaran evidencia inmutable (foto por día), no archivos que se reescriben · el Juez (V6) en Gilbert marcó 'hash distinto' en el catálogo de Mapa del día anterior.
- 2026-12-29 · V3 ignora en JSON los enteros bajo claves de id de snapshot o timestamp en ms (`snapshot_id`, `snapshot-id`, `*-ms`, `*_ms`) y el `snap-<id>-` de las rutas de Iceberg · son enteros estructurales aleatorios de 13-19 dígitos que pasan Luhn ~10% de las veces; hacían a V3 (y a 2 tests) fallar al azar y rompían `make verify` en un clon limpio por `runs/evidence/E3_iceberg.json`. Un PAN en un string sigue contando (test de regresión).
