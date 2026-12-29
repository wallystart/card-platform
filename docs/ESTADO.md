# Estado del proyecto — 2026-12-29

Proyecto de práctica end-to-end: plataforma de datos de un emisor/procesador de tarjetas (estilo Pomelo) con un
cliente global ficticio (QuickBite), operada por un equipo de 8 agentes con nombre y cerrada por un verificador
independiente. Todo con datos y parámetros de mercado **sintéticos**.

## Cómo levantarlo

```bash
make setup            # uv sync
make demo             # ≈4 min desde cero: playbooks → datos → semana agéntica → dominio + catálogo → consola → Juez → servicios
make demo-stop        # baja API, receptor, tablero y consola
```

Piezas sueltas: `make run` (pipeline determinista batch) · `make week` / `make day DAY=…` (equipo de agentes) ·
`make verify` (Juez, exit ≠ 0 si FAIL) · `make replay DAY=…` · `make playbooks` · `make catalog` ·
`make impact COL=capa.tabla.columna` · `make domains` · `make board` · `make console` · `make api` · `make receiver` ·
`make gilbert-deploy` / `make gilbert-sync`. Guion de 5 minutos: [`docs/DEMO.md`](DEMO.md).

Gilbert (ver [`docs/GILBERT.md`](GILBERT.md)): OpenMetadata 2.1.2 en `:8585`, Airflow 3 en `:8080` con el DAG
`cardplat_daily` (un día de negocio por run, cada tarea es el paso de un agente) y la corrida a escala grande
(`--scale big`, 50k usuarios × 30 días). El cron de antes quedó comentado (`make gilbert-cron-on` lo restaura).

## Qué está hecho

| Épica | Estado | Qué hay |
|---|---|---|
| E0 Base | ✅ | uv + Makefile, manifiesto por corrida, logs JSON, acceso a Gilbert por clave |
| E1 Playbooks | ✅ | 7 mercados + QuickBite validados con pydantic; resolvedor con 7 reglas de conflicto; escenarios (cepo on/off, devaluación, inflación) con diff |
| E2 Datos sintéticos | ✅ | Entidades, autorizaciones ISO-8583-like por región, archivos de red, USDC on-chain, crédito/cobranza, ops de consola, 12 tipos de anomalía con verdad y 5 casos ambiguos (E2-S8) |
| E3 Contratos e ingesta | ✅ | JSON Schema versionado (v2 compatible e incompatible), token vault HMAC, bronze con DLQ, dedupe entre regiones, marca de agua |
| E4 dbt | ✅ | 18 modelos silver + 7 gold, tests dbt, FX/inflación (nominal vs real), una sola definición de cliente activo, métricas con confianza calculada |
| E5 Conciliación | ✅ | Máquina de estados, matching por referencia y heurístico con regla y score, liquidación fiat + USDC, excepciones accionables en `pendiente_humano`, replay seguro; no adivina: los casos con más de una lectura quedan `AMBIGUOUS` (E5-S6) |
| E6 API y consola | ✅ | FastAPI con client-credentials, OpenAPI, webhooks firmados con backoff, consola Streamlit con auditoría que vuelve al lake |
| E7 Catálogo | ✅ | OpenMetadata en Gilbert cargado por REST; catálogo propio JSON/HTML; impacto de columna; MCP propio (3 herramientas) |
| E8 Agentes | ✅ | Ledger SQLite, estado vivo, runtime + gateway de modelos (Claude opcional, reglas por defecto), A2A-lite, subagentes de construcción, corrida diaria con re-planificación |
| E9 Juez | ✅ | V1–V6 + gobierno, reporte md/json, gate por exit code; V5 con matriz de confusión y matches equivocados |
| E10 Orquestación | ✅ | Cron en Gilbert (E10-S1, ahora apagado); manifiesto de dominio (fraude) que provisiona todo; Airflow 3 en Gilbert con un DAG generado desde los manifiestos: 19 días procesados, Juez en PASS |
| E11 Tableros | ✅ | Agentes, ROI por logs (antes/después), negocio con SQL y confianza |
| E12 Demo | ✅ | `make demo`, guion, este documento |

Números de la última corrida (escala chica, semilla 42, 2000 usuarios, 7 días + 12 de cola de red; 2026-12-29):
8.352 autorizaciones, 7.791 presentaciones, 470 anomalías inyectadas (373 de los 12 tipos de E2-S7 y 97 ambiguas
de E2-S8).

| Conciliador contra la verdad (V5) | Precisión | Recall |
|---|---|---|
| 12 tipos de E2-S7 (con umbral 0,98 / 0,95) | 1,000 | 1,000 |
| `ambiguous_twin_purchase` (30) | 1,000 | 1,000 |
| `ambiguous_partial_presentments` (30) | 1,000 | 1,000 |
| `ambiguous_multi_candidate` (11) | 1,000 | 1,000 |
| `late_out_of_window` (15) | 1,000 | 1,000 |
| `fx_tolerance_edge` (11) | 1,000 | 0,545 |

- En los ambiguos, recall 1,000 quiere decir que el conciliador **se abstiene** bien: marca `AMBIGUOUS` con la
  autorización verdadera entre los candidatos. No los resuelve: 86 presentaciones esperan a un humano.
- Los bordes de FX a 2 unidades mínimas salen como `AMOUNT_MISMATCH_UNEXPLAINED` (5 de 11); la tolerancia de
  1 unidad no cambió.
- Matches definitivos equivocados: 0 de 7.681 (el conciliador anterior: 17 con los mismos datos).
- A 10.000 usuarios (semilla 7): 4 ambigüedades naturales bajan la precisión de `AMBIGUOUS` a 0,927–0,973, recall de
  `fx_tolerance_edge` 0,510, 0 matches equivocados de 38.640 (antes: 82). A esa escala `usdc_missing` da recall 0,5:
  un lote liquidado el último día todavía está dentro de la tolerancia de confirmación (ver `docs/BLOQUEOS.md`).

V2 cierra la plata en 35 (moneda, día), 72 días de presentaciones y 72 lotes; 0 PAN/PII en 3.821 objetos escaneados;
reproducible por hash en 29 tablas; 160 tareas de agentes con evidencia verificada. 132 tests (127 AC de 56 specs);
Juez en PASS en los 8 chequeos (`runs/verify/latest.md`). `make demo` completo: 250 s.

## Qué no está hecho
- **Iceberg** (E3-S4) cubre solo `bronze.presentments` (un snapshot por día, time travel probado); el pipeline
  sigue escribiendo Parquet plano.
- **Modo LLM de los agentes:** el gateway está listo (Claude Opus 5.5 con fallbacks del lado del servidor) pero las
  corridas y los tests usan reglas deterministas (costo 0). Activarlo: `uv sync --extra llm` y `ANTHROPIC_API_KEY`.
- **Capturas** en `docs/img/` (Playwright sobre Chrome contra los servicios de la demo).

## Decisiones clave
Una línea por decisión en [`docs/DECISIONES.md`](DECISIONES.md). Las que más pesan:
- La conciliación es una **función pura de silver + fecha de corte**: idempotente y capaz de reconstruir cualquier día.
- **Toda** diferencia de plata queda en `pendiente_humano`, incluso las explicadas; el ledger rechaza que un agente
  apruebe.
- Tokenización antes de bronze; el vault no guarda PAN; V3 escanea lake, runs, state y el ledger.
- `make week` recorre el horizonte completo y la verificación completa corre al cierre; V4 compara el resultado
  incremental día a día contra el batch.
- Acciones de operadores (consola/API) son entradas externas que sobreviven a la regeneración y entran a V4.

## Qué salió mal (y lo encontró el sistema)
El verificador y los tests encontraron bugs reales durante la construcción; todos quedaron como decisión + test:
1. **Estado USDC pisado por un faltante fiat**: un lote con faltante perdía el "esperando confirmación". Lo vio V2 en la
   corrida diaria; Atlas re-planificó 2 veces y escaló, como debía.
2. **Dinero como `double`**: DuckDB suma BIGINT en HUGEINT y lo exporta a Parquet como double. Lo destapó el test de
   cuotas exactas; ahora V2 chequea que toda columna `*_minor` sea entera.
3. **Día 1 sin liquidaciones**: columnas de dinero tipo NULL en recon → esquemas Arrow explícitos.
4. **Evidencia mutable**: Mapa declaraba un archivo que se reescribe cada día; V6 marcó "hash distinto" en Gilbert →
   fotos inmutables por día.
5. **PAN duplicados a 50k tarjetas** (paradoja del cumpleaños con 9 dígitos aleatorios): lo frenó el test `unique` de
   dbt en la corrida grande de Gilbert.
6. **Falsos positivos de Luhn**: UUIDs, decimales de floats y fechas encadenadas pasaban Luhn → regex restringido a
   formatos reales de PAN.
7. **Replay no reconstruía gold**: V4 lo detectó después de un bloqueo de consola.
8. **Duplicadas indistinguibles**: una presentación duplicada idéntica el mismo día no se puede atribuir; se modeló
   como re-presentación al día siguiente (como hace una red).

## Qué haría distinto
- Empezar por el contrato de cada tabla de salida (tipos de dinero, esquemas explícitos) antes que por los modelos:
  tres de los bugs fueron de tipos.
- Medir el recall diario con una verdad "as-of" (qué anomalías eran detectables ese día) en vez de solo precisión
  diaria + recall al cierre.
- Separar el estado de agentes en eventos (append-only) y derivar el estado vivo, en lugar de mezclar ledger de tareas
  y latidos en la misma base.
- Escala: la corrida diaria re-construye silver completo; con volumen real haría modelos incrementales en dbt y
  particiones por fecha en silver.
