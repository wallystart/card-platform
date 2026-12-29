# Estado del proyecto — 2026-12-29

Proyecto de práctica end-to-end: la plataforma de datos de un emisor y procesador de tarjetas (estilo Pomelo) con un
cliente global ficticio (QuickBite). La opera un equipo de 8 agentes con nombre y la cierra el Juez, un agente
independiente. Los datos y los parámetros de mercado son **sintéticos**.

## Cómo levantarlo

```bash
make setup            # uv sync
make demo             # ≈4 min desde cero: playbooks → datos → semana agéntica → dominio + catálogo → consola → Juez → servicios
make demo-stop        # baja API, receptor, tablero y consola
```

Objetivos sueltos del `Makefile`:

| Objetivo | Qué hace |
|---|---|
| `make run` | pipeline determinista por lote (batch) |
| `make week`, `make day DAY=…` | equipo de agentes |
| `make verify` | verificación completa del Juez; sale con código distinto de 0 si da FAIL |
| `make replay DAY=…` | reprocesa un día de negocio |
| `make playbooks`, `make catalog`, `make domains` | programas, catálogo y manifiestos de dominio |
| `make impact COL=capa.tabla.columna` | análisis de impacto de una columna |
| `make board`, `make console`, `make api`, `make receiver` | servicios sueltos |
| `make gilbert-deploy`, `make gilbert-sync` | código a Gilbert y evidencia de vuelta |

Guion de 5 minutos: [`docs/DEMO.md`](DEMO.md).

Gilbert (ver [`docs/GILBERT.md`](GILBERT.md)):
- OpenMetadata 2.1.2 en `:8585`.
- Airflow 3 en `:8080` con el DAG `cardplat_daily`: un día de negocio por ejecución del DAG, y cada tarea es el paso de
  un agente.
- La ejecución a escala grande (`--scale big`, 50000 usuarios × 30 días).
- El cron de antes quedó comentado; `make gilbert-cron-on` lo restaura.

## Qué está hecho

| Épica | Estado | Qué hay |
|---|---|---|
| E0 Base | ✅ | uv y Makefile, manifiesto por ejecución, logs JSON, acceso a Gilbert por clave |
| E1 Playbooks | ✅ | 7 playbooks de mercado y el playbook de cliente de QuickBite, validados con pydantic; resolvedor con 7 reglas de conflicto; escenarios (control cambiario on/off, devaluación, inflación) con diff |
| E2 Datos sintéticos | ✅ | Entidades, autorizaciones tipo ISO 8583 por región, archivos de la red, USDC en cadena, crédito y cobranza, operaciones de consola, 12 tipos de anomalía con verdad y 5 casos ambiguos (E2-S8) |
| E3 Contratos e ingesta | ✅ | JSON Schema versionado (v2 compatible e incompatible), token vault HMAC, bronze con DLQ, deduplicación entre regiones, marca de agua |
| E4 dbt | ✅ | 18 modelos silver y 7 gold, tests dbt, FX e inflación (nominal vs real), una sola definición de cliente activo, métricas con confianza calculada |
| E5 Conciliación | ✅ | Máquina de estados; emparejamiento por referencia y por heurística, con regla y score; liquidación fiat y USDC; excepciones accionables en `pendiente_humano`; replay seguro. El conciliador no adivina: los casos con más de una lectura quedan `AMBIGUOUS` (E5-S6) |
| E6 API y consola | ✅ | FastAPI con client-credentials, OpenAPI, webhooks firmados con espera exponencial, consola Streamlit con auditoría que vuelve al lake |
| E7 Catálogo | ✅ | OpenMetadata en Gilbert cargado por REST; catálogo propio JSON y HTML; impacto de columna; servidor MCP propio (3 herramientas) |
| E8 Agentes | ✅ | Ledger SQLite, estado vivo, runtime y gateway de modelos (Claude opcional, reglas por defecto), A2A-lite, subagentes de construcción, ejecución diaria con re-planificación |
| E9 Juez | ✅ | V1–V6 y gobierno, reporte md y json, gate por código de salida; V5 con matriz de confusión y emparejamientos equivocados |
| E10 Orquestación | ✅ | Cron en Gilbert (E10-S1, ahora apagado); manifiesto de dominio (fraude) que provisiona todo; Airflow 3 en Gilbert con un DAG generado desde los manifiestos: 19 días de negocio procesados, Juez en PASS |
| E11 Tableros | ✅ | Agentes, ROI por logs (antes y después), negocio con SQL y confianza |
| E12 Demo | ✅ | `make demo`, guion, este documento |

## Números de la última ejecución

Escala chica: semilla 42, 2000 usuarios, 7 días de negocio y 12 de cola de la red; 2026-12-29.
8352 autorizaciones, 7791 presentaciones y 470 anomalías inyectadas: 373 de los 12 tipos de E2-S7 y 97 ambiguas de
E2-S8.

| Conciliador contra la verdad (V5) | Precisión | Recall |
|---|---|---|
| 12 tipos de E2-S7 (umbral 0.98 / 0.95) | 1.000 | 1.000 |
| `ambiguous_twin_purchase` (30) | 1.000 | 1.000 |
| `ambiguous_partial_presentments` (30) | 1.000 | 1.000 |
| `ambiguous_multi_candidate` (11) | 1.000 | 1.000 |
| `late_out_of_window` (15) | 1.000 | 1.000 |
| `fx_tolerance_edge` (11) | 1.000 | 0.545 |

- En los ambiguos, recall 1.000 quiere decir que el conciliador **se abstiene** bien: marca `AMBIGUOUS` con la
  autorización verdadera entre los candidatos. El conciliador no los resuelve: 86 presentaciones esperan a una persona.
- Los bordes de FX a 2 unidades mínimas salen como `AMOUNT_MISMATCH_UNEXPLAINED` (5 de 11). La tolerancia de 1 unidad
  mínima no cambió.
- Emparejamientos definitivos equivocados: 0 de 7681. El conciliador anterior hacía 17 con los mismos datos.
- A 10000 usuarios (semilla 7):
  - 4 ambigüedades naturales bajan la precisión de `AMBIGUOUS` a 0.927–0.973;
  - el recall de `fx_tolerance_edge` es 0.510;
  - hay 0 emparejamientos equivocados de 38640 (antes: 82);
  - `usdc_missing` da recall 0.5: un lote liquidado el último día todavía está dentro de la tolerancia de
    confirmación (ver `docs/BLOQUEOS.md`).

Verificación completa:
- V2 cierra la plata en 35 pares (moneda, día), 72 días de presentaciones y 72 lotes.
- V3: 0 PAN ni PII en 3847 objetos escaneados.
- V4: hash idéntico en 29 tablas.
- V6: 155 tareas de agentes con evidencia verificada.
- 139 tests (134 AC de 57 specs). Juez en PASS en los 9 chequeos (`runs/verify/latest.md`).
- `make demo` completo: 250 s. Los 19 días de negocio pasan la verificación diaria al primer intento.
- Un viaje que cruza la medianoche (incremento al día siguiente de su presentación) queda `LATE_INCREMENT` pendiente
  y se resuelve solo cuando llega el incremento (E5-S7). La ventana es por MCC (`config/increment_windows.yaml`).

## Qué no está hecho
- **Iceberg** (E3-S4) cubre solo `bronze.presentments`: un snapshot por día, time travel probado. El pipeline sigue
  escribiendo Parquet plano.
- **Modo LLM de los agentes:** el gateway está listo (Claude Opus 5.5 con fallbacks del lado del servidor), pero las
  ejecuciones y los tests usan reglas deterministas (costo 0). Para activarlo: `uv sync --extra llm` y
  `ANTHROPIC_API_KEY`.
- **Capturas** en `docs/img/` (Playwright sobre Chrome contra los servicios de la demo).

## Decisiones clave
Una línea por decisión en [`docs/DECISIONES.md`](DECISIONES.md). Las que más pesan:
- La conciliación es una **función pura de silver y de la fecha de corte**: es idempotente y reconstruye cualquier día.
- **Toda** excepción monetaria queda en `pendiente_humano`, incluso las explicadas. El ledger rechaza que un agente la
  apruebe.
- La ingesta tokeniza antes de bronze. El vault no guarda el PAN. V3 escanea el lake, `runs/`, `state/` y el ledger.
- `make week` recorre el horizonte completo y la verificación completa corre al cierre. V4 compara el resultado
  incremental, día por día, contra el resultado por lote.
- Las acciones de operadores (consola y API) son entradas externas: sobreviven a la regeneración y entran a V4.

## Qué salió mal (y lo encontró el sistema)
El Juez y los tests encontraron bugs reales durante la construcción. Cada uno quedó como decisión y como test:
1. **Estado USDC pisado por un faltante fiat**: un lote con faltante perdía el "esperando confirmación". V2 lo vio en la
   ejecución diaria; Atlas re-planificó 2 veces y escaló, como debía.
2. **Dinero como `double`**: DuckDB suma BIGINT en HUGEINT y lo exporta a Parquet como double. Lo destapó el test de
   cuotas exactas. Ahora V2 verifica que toda columna `*_minor` sea entera.
3. **Día 1 sin liquidaciones**: las columnas de dinero de recon quedaban de tipo NULL. Solución: esquemas Arrow
   explícitos.
4. **Evidencia mutable**: Mapa declaraba un archivo que se reescribe cada día y V6 marcó "hash distinto" en Gilbert.
   Solución: fotos inmutables por día.
5. **PAN duplicados con 50000 tarjetas** (paradoja del cumpleaños con 9 dígitos aleatorios): lo frenó el test `unique`
   de dbt en la ejecución grande de Gilbert.
6. **Falsos positivos de Luhn**: UUIDs, decimales de floats y fechas encadenadas pasaban Luhn. Solución: regex
   restringida a los formatos reales de PAN.
7. **El replay no reconstruía gold**: V4 lo detectó después de un bloqueo de tarjeta desde la consola.
8. **Duplicadas indistinguibles**: nadie puede atribuir una presentación duplicada idéntica del mismo día. El generador
   la modela como re-presentación al día siguiente, como hace una red.

## Qué haría distinto
- Empezar por el contrato de cada tabla de salida (tipos de dinero, esquemas explícitos) antes que por los modelos:
  tres de los bugs fueron de tipos.
- Medir el recall diario con una verdad "as-of" (qué anomalías eran detectables ese día), en vez de solo precisión
  diaria y recall al cierre.
- Separar el estado de los agentes en eventos (append-only) y derivar el estado vivo, en lugar de mezclar el ledger de
  tareas y los latidos en la misma base.
- Escala: la ejecución diaria reconstruye silver completo. Con volumen real haría modelos incrementales en dbt y
  particiones por fecha en silver.
