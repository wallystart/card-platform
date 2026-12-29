# card-platform

Plataforma de datos de un emisor y procesador de tarjetas, operada por un equipo de agentes con roles y cerrada por un
verificador independiente. Es un proyecto de práctica end-to-end: todos los datos, clientes y parámetros de mercado
son **sintéticos**.

**El caso:** una super-app de delivery global (ficticia: QuickBite) quiere dar crédito para consumos dentro de su app
en varios países de LatAm. Trae su propio playbook (pricing, underwriting, cobranza) y hay que encajarlo en el
playbook de cada mercado (inflación alta y control cambiario activable en AR, topes de tasa, cuotas) o en una tarjeta
global con liquidación en USD/USDC.

![Tablero de agentes](docs/img/tablero_agentes.png)

## Qué hace

```mermaid
flowchart LR
  PB[Playbooks<br/>mercado × cliente] --> GEN[Datos sintéticos<br/>+ anomalías etiquetadas]
  GEN --> LAND[landing<br/>eventos + archivos de red + USDC]
  LAND -->|contratos + tokenización| BR[bronze]
  BR -->|dbt| SI[silver] -->|dbt| GO[gold]
  SI --> REC[Conciliación 3 vías<br/>auth ↔ red ↔ liquidación]
  REC --> EXC[excepciones<br/>pendiente_humano]
  GO --> CAT[Catálogo<br/>OpenMetadata + MCP]
  SI --> API[API + webhooks<br/>consola de operaciones]
  API -->|bloqueos, ajustes| LAND
  REC & GO & CAT --> JUEZ{{Verificador}}
```

- **Playbooks:** resuelve playbook de cliente × playbook de mercado y detecta conflictos (por ejemplo, precios en
  USD con control cambiario, o una tasa por encima del tope del mercado).
- **Datos sintéticos** del ciclo completo: KYC, tarjetas, autorizaciones, reversas, presentaciones de la red,
  liquidación fiat y USDC, crédito, cuotas, mora y bloqueos desde la consola. Con 12 tipos de anomalía inyectada y
  etiquetada para medir al conciliador, y 5 casos ambiguos donde los datos solos no alcanzan para decidir.
- **Ingesta con contratos:** JSON Schema versionado, el PAN se tokeniza antes de bronze (nunca entra al lake),
  dedupe entre regiones y DLQ para eventos inválidos o con schema drift.
- **dbt** de silver a gold, con **una sola definición de "cliente activo"** y métricas que muestran su SQL y su
  confianza calculada.
- **Conciliación de 3 vías** con máquina de estados por transacción. Ninguna diferencia de plata se resuelve sola:
  todas quedan en `pendiente_humano`. El conciliador no adivina: si una presentación tiene más de una lectura posible,
  la marca `AMBIGUOUS` con sus candidatos y decide un humano.
- **API estilo emisor** (FastAPI), webhooks firmados y una consola de operaciones para call center (Streamlit).
- **Catálogo** en OpenMetadata con dominios, owners, glosario, linaje hasta landing y análisis de impacto de columnas.
- **Equipo de 8 agentes con nombre** (Atlas, Aduana, Forja, Lupa, Balanza, Mapa, Brújula y Juez), coordinados por un
  ledger, con tablero de estado (trabajando, ocioso, dormido, bloqueado) y ROI medido solo con logs del sistema.

## El verificador

Juez es de solo lectura: no arregla nada, juzga con evidencia y da `PASS` o `FAIL`.

| Chequeo | Pregunta |
|---|---|
| V1 Spec ↔ tests | ¿Cada criterio de aceptación tiene un test y pasa? |
| V2 Conservación del dinero | ¿Cierra la plata por moneda, día y lote? |
| V3 Seguridad del dato | ¿Hay un PAN o PII en el lake, los logs o las salidas de los agentes? |
| V4 Idempotencia | ¿Reprocesar un día da los mismos hashes? |
| V5 Calidad del conciliador | ¿Precisión y recall contra la verdad etiquetada? |
| V6 Afirmaciones de agentes | ¿Lo que un agente dice que hizo, existe? |
| Gobierno | ¿Catálogo completo y programas válidos contra las reglas del mercado? |

Durante la construcción, el verificador encontró bugs reales: montos guardados como `double` en vez de enteros, un
estado USDC pisado por un faltante de la liquidación fiat, un agente que declaraba como evidencia un archivo que se
reescribía cada día y PAN duplicados a 50k tarjetas. Están en [`docs/ESTADO.md`](docs/ESTADO.md).

## Cómo correrlo

Requiere Python 3.11+ y [`uv`](https://docs.astral.sh/uv/).

```bash
make setup     # instala dependencias
make demo      # ≈4 min desde cero: datos → pipeline → conciliación → agentes → verificador → servicios
make test      # tests
make verify    # verificador (exit ≠ 0 si da FAIL)
make demo-stop # baja los servicios
```

Guion de demo de 5 minutos con capturas: [`docs/DEMO.md`](docs/DEMO.md). Último reporte del verificador:
[`runs/verify/latest.md`](runs/verify/latest.md).

## Stack

Python, DuckDB, Parquet, dbt (`dbt-duckdb`), JSON Schema, pydantic, FastAPI, Streamlit, SQLite y OpenMetadata.
Corre en una sola máquina a propósito, para iterar rápido; en Gilbert (un mini PC Linux) corren OpenMetadata y
Airflow 3, que procesa un día de negocio por run. Cada pieza tiene su equivalente en un stack de nube:
DuckDB por Spark, Parquet local por S3 con Delta o Iceberg, y Airflow en docker por un Airflow gestionado.

## Cómo se construyó

El diseño (el caso, el backlog, las reglas duras y el verificador) es mío. La implementación la hizo un equipo de
agentes con Claude Code, historia por historia. Cada historia tiene una spec mínima en [`specs/`](specs/), tests que
la nombran, una ejecución real con evidencia en `runs/` y pasa por el verificador. El plan original está en
[`BACKLOG.md`](BACKLOG.md) y [`CLAUDE.md`](CLAUDE.md); el contexto de dominio, en
[`docs/CONTEXTO.md`](docs/CONTEXTO.md).

Hay dos equipos de agentes, y conviene no confundirlos:

- **Equipo de construcción**, en [`.claude/agents/`](.claude/agents/): 3 subagentes de Claude Code
  (`forja-builder`, `lupa-tester` y `juez-verifier`) que construyeron el proyecto historia por historia. No forman
  parte de la plataforma que corre.
- **Equipo de operación**, en [`src/cardplat/agents/`](src/cardplat/agents/): los 8 agentes que operan la
  plataforma todos los días (Atlas, Aduana, Forja, Lupa, Balanza, Mapa, Brújula y Juez). Cada uno tiene su Agent
  Card en [`cards/`](src/cardplat/agents/cards/); son los que corren en Airflow y aparecen en el tablero.

Algunos nombres se repiten porque los dos equipos escriben en el mismo ledger. Así el tablero muestra tanto el
trabajo de construir el proyecto como el de operarlo.

## Límites

- Datos y parámetros de mercado sintéticos: no reflejan regulación real.
- Datos sintéticos: los 12 tipos de anomalía "limpios" salen con precisión y recall 1,000. Los casos ambiguos dan
  números menos redondos (semilla 42, 2.000 usuarios; detalle en `runs/evidence/E5_S6_ambiguas/`):
  - Las 86 presentaciones de los cuatro casos ambiguos de matching terminan en `AMBIGUOUS` (recall 1,000) con la
    autorización verdadera entre los candidatos, pero el conciliador **no las resuelve**: quedan para un humano.
  - Diferencias de FX en el borde de la tolerancia (1 unidad mínima): recall **0,545** (6 de 11). Las que quedan a 2
    unidades salen como `AMOUNT_MISMATCH_UNEXPLAINED`. La tolerancia no se tocó para mejorar el número.
  - Matches definitivos contra la autorización equivocada: **0** de 7.681. El conciliador anterior hacía 17 con los
    mismos datos (16 de las 30 compras gemelas, a cara o cruz).
  - A 10.000 usuarios (semilla 7) aparecen 4 ambigüedades que nadie inyectó: la precisión de `AMBIGUOUS` baja a
    0,927–0,973. En esas 4, el conciliador anterior hacía un match equivocado.
- Iceberg cubre una sola tabla.
- El modo LLM de los agentes está listo pero apagado: las corridas usan reglas deterministas.

— Julian Biltes ([@wallystart](https://github.com/wallystart))
