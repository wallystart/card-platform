# CLAUDE.md — Card Platform + Agentic Data Team (proyecto de práctica)

> Leé esto entero antes de tocar nada. Después leé `BACKLOG.md` y `docs/CONTEXTO.md`.

## Qué es esto

Un proyecto de práctica **end-to-end** que simula la plataforma de datos de un procesador/emisor de tarjetas
tipo Pomelo (infraestructura de pagos LatAm + tarjeta global), operado por un **equipo de agentes con roles**
y cerrado por un **verificador** independiente.

El objetivo es tener algo **real, ejecutado y medible**: todo lo que se construya tiene que poder
**mostrarse corriendo** y **explicarse en 2 minutos**.

## Cómo trabajar (modo desatendido)

- Julian no está mirando. **No hagas preguntas que frenen el trabajo**: tomá la lectura más razonable, anotala en
  `docs/DECISIONES.md` (una línea por decisión, con fecha y por qué) y seguí.
- Trabajá **épica por épica, en el orden del backlog**. Cada historia termina con:
  1. spec en `specs/` (formato mínimo, ver abajo) → 2. tests que fallan → 3. código → 4. tests en verde →
  5. **ejecución real** (no solo tests: correr el pipeline y guardar evidencia en `runs/`) → 6. tilde en `BACKLOG.md`.
- Commits chicos y frecuentes, mensaje con el ID de la historia (`E3-S2: motor de conciliación 3 vías`).
- Si algo se traba más de ~3 intentos, dejalo documentado en `docs/BLOQUEOS.md` con lo que probaste y pasá a la
  siguiente historia que no dependa de esa.
- **Al final de cada épica**, corré el verificador (`make verify`) y guardá el reporte en `runs/verify/`.
- Antes de cortar, actualizá `docs/ESTADO.md`: qué quedó hecho, qué no, cómo levantar todo, y la demo de 5 minutos.

## SDD extremadamente simple

Una spec = un archivo `specs/<ID>-<slug>.md` con **solo** estas secciones (plantilla en `specs/TEMPLATE.md`):

```
# <ID> <título>
## Por qué        (1-3 líneas, el problema de negocio)
## Qué            (1-5 bullets)
## Criterios      (AC-1, AC-2… en formato Dado/Cuando/Entonces; cada uno testeable)
## Fuera de alcance
```

Reglas: cada `AC-n` tiene **al menos un test** que lo nombra (`test_<id>_ac1_...`). El verificador chequea esa
trazabilidad. Nada de documentos largos: si una spec pasa de una pantalla, partila.

## Stack (local-first, liviano)

- Python 3.11+, `uv` para entorno y dependencias, `make` como entrada única.
- DuckDB como motor local + `dbt-duckdb` para Silver→Gold. Parquet en `lake/` (bronze/silver/gold).
- Opcional / épicas avanzadas: Apache Iceberg con `pyiceberg` (catálogo SQL), Airflow y OpenMetadata en Gilbert.
- FastAPI (API de operaciones de tarjetas tipo Pomelo), Streamlit (consola de operaciones y tablero de agentes).
- pytest + hypothesis (propiedades) + tests de dbt.
- SQLite para el **ledger de agentes** (`state/agents.db`).

Elegí siempre la opción más simple que corra. Si algo pesado no levanta, usá el fallback que dice el backlog.

## Gilbert (mini PC Linux de Julian en su red)

- Acceso: `ssh gilbert`. **La contraseña NO va en el repo, ni en archivos, ni en logs.** Julian te la pasa en el
  prompt de la sesión. Primera tarea (E0-S3): configurar acceso por clave (`ssh-keygen` + `ssh-copy-id gilbert`) y
  desde ahí no usar más la contraseña.
- Antes de instalar algo, medí recursos (`nproc`, `free -h`, `df -h`, `docker info`) y anotalo en `docs/GILBERT.md`.
- Usalo para: servicios en docker (OpenMetadata, Postgres/MinIO si hacen falta, Airflow), corridas largas de
  generación de datos, y como "entorno productivo" de la demo.
- No borres nada que ya exista en Gilbert. Todo lo tuyo va bajo `~/card-platform/` y en un compose propio.
  Si un puerto está ocupado, usá otro y anotalo.

## Reglas duras (no negociables)

1. **Nunca un PAN real ni con formato válido en el lake.** El generador produce PAN de prueba solo en la zona
   "red de tarjetas" simulada; antes de bronze se **tokeniza**. El verificador escanea todo `lake/` con Luhn.
2. **Dinero en enteros** (centavos / unidad mínima) + código de moneda ISO 4217. Nunca floats para montos.
3. **Idempotencia**: correr dos veces el mismo día no cambia el resultado (el verificador lo prueba con hashes).
4. **Ground truth**: toda anomalía inyectada por el generador queda etiquetada en `lake/_truth/` para medir al
   conciliador. El conciliador **no** puede leer `_truth/`.
5. **Los agentes no deciden plata.** Ningún agente ajusta, reversa ni da por buena una diferencia monetaria:
   proponen, y queda en `pendiente_humano`. (Igual que el post de referencia: "frenar y preguntar cuando hay plata".)
6. **Los números de mercado (inflación, FX, percepciones, cuotas) son parámetros sintéticos**, no la regulación
   real. Marcalo así en el código y en la UI.
7. Nombres de clientes ficticios (ej. "QuickBite"). No usar marcas reales en datos ni dashboards.

## Definición de terminado (global)

- `make demo` levanta todo desde cero y muestra: datos generados → pipeline → conciliación → API/consola →
  catálogo → tablero de agentes → reporte del verificador en PASS.
- `make test` en verde, `make verify` en PASS, `docs/ESTADO.md` al día.
