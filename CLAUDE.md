# CLAUDE.md — Card Platform + Agentic Data Team (proyecto de práctica)

Idioma: es. Idioma de respuesta: es. Código: en.

> Leé este archivo entero antes de cambiar cualquier archivo. Después leé `BACKLOG.md` y `docs/CONTEXTO.md`.

## Objetivo

Este repo es un proyecto de práctica **end-to-end**. Simula la plataforma de datos de un procesador y emisor de
tarjetas tipo Pomelo (infraestructura de pagos LatAm y tarjeta global). Lo opera un **equipo de agentes con roles** y lo
cierra el **Juez**, un agente independiente.

Todo lo que construyas DEBE ser **real, ejecutado y medible**: DEBE poder **mostrarse corriendo** y **explicarse en 2
minutos**.

## Reglas duras (no negociables)

1. NO DEBE haber un PAN real ni con formato válido en el lake. El generador produce PAN de prueba solo en la zona de la
   red de tarjetas simulada (`lake/landing/network/`). La ingesta **tokeniza** el PAN antes de bronze. El Juez escanea
   todo `lake/` con Luhn.
2. El dinero DEBE ir en enteros (centavos o unidad mínima) más el código de moneda ISO 4217. NO DEBE haber floats para
   montos.
3. **Idempotencia**: correr dos veces el mismo día de negocio NO DEBE cambiar el resultado. El Juez lo prueba con hashes.
4. **Verdad (ground truth)**: el generador DEBE etiquetar cada anomalía que inyecta en `lake/_truth/`, para medir al
   conciliador. El conciliador NO DEBE leer `lake/_truth/`.
5. **Los agentes no deciden plata.** Ningún agente ajusta, reversa ni da por buena una diferencia monetaria. Los agentes
   proponen, y la propuesta queda en `pendiente_humano` ("frenar y preguntar cuando hay plata", como en el post de
   referencia).
6. Los números de mercado (inflación, FX, percepciones, cuotas) son **parámetros sintéticos**, no la regulación real.
   Marcalo así en el código y en la UI.
7. Los clientes DEBEN tener nombres ficticios (por ejemplo, "QuickBite"). NO DEBE haber marcas reales en datos ni en
   tableros.

## Cómo trabajar (modo desatendido)

- Julian no está mirando. NO DEBE hacer preguntas que frenen el trabajo. Si una lectura es dudosa:
  1. Elegí la lectura más razonable.
  2. Anotala en `docs/DECISIONES.md`: una línea por decisión, con fecha y por qué.
  3. Seguí.
- Trabajá épica por épica, en el orden de `BACKLOG.md`. Cada historia termina con estos pasos, en orden:
  1. Spec en `specs/` (formato en la sección "Specs").
  2. Tests que fallan.
  3. Código.
  4. Tests en verde.
  5. **Ejecución real**: correr el pipeline (no solo los tests) y guardar la evidencia en `runs/`.
  6. Tilde de la historia en `BACKLOG.md`.
- Hacé commits chicos y frecuentes. El mensaje lleva el ID de la historia. Ejemplo: `E3-S2: motor de conciliación 3
  vías`.
- Si una historia se traba después de 3 intentos, documentala en `docs/BLOQUEOS.md` con lo que probaste. Después pasá a
  la siguiente historia que no dependa de esa.
- Al final de cada épica, corré `make verify` y guardá el reporte en `runs/verify/`.
- Antes de cortar, actualizá `docs/ESTADO.md` con: qué quedó hecho, qué no, cómo levantar todo y la demo de 5 minutos.

## Specs (SDD extremadamente simple)

Una spec es un archivo `specs/<ID>-<slug>.md` con **solo** estas secciones. La plantilla está en `specs/TEMPLATE.md`.

```
# <ID> <título>
## Por qué        (1-3 líneas, el problema de negocio)
## Qué            (1-5 bullets)
## Criterios      (AC-1, AC-2… en formato Dado/Cuando/Entonces; cada uno testeable)
## Fuera de alcance
```

- Cada `AC-n` DEBE tener **al menos un test** que lo nombre: `test_<id>_ac1_...`. El Juez verifica esa trazabilidad (V1).
- Si una spec pasa de una pantalla, partila en dos specs. NO DEBE haber documentos largos.

## Stack (local-first, liviano)

- Python 3.11 o más, `uv` para entorno y dependencias, `make` como entrada única.
- DuckDB como motor local y `dbt-duckdb` para silver → gold. Parquet en `lake/` (bronze, silver, gold).
- Opcional, para las épicas avanzadas: Apache Iceberg con `pyiceberg` (catálogo SQL), Airflow y OpenMetadata en Gilbert.
- FastAPI (API de operaciones de tarjetas tipo Pomelo) y Streamlit (consola de operaciones y tablero de agentes).
- pytest, hypothesis (propiedades) y tests de dbt.
- SQLite para el **ledger de agentes** (`state/agents.db`).

Elegí siempre la opción más simple que corra. Si algo pesado no levanta, usá el fallback que dice `BACKLOG.md`.

## Gilbert (mini PC Linux de Julian en su red)

- Acceso: `ssh gilbert`.
- La contraseña de Gilbert NO DEBE ir en el repo, ni en archivos, ni en logs. Julian te la pasa en el prompt de la
  sesión.
- Primera tarea (E0-S3): configurar el acceso por clave (`ssh-keygen` y `ssh-copy-id gilbert`). Desde ahí NO DEBE usar
  la contraseña.
- Antes de instalar algo en Gilbert, medí los recursos (`nproc`, `free -h`, `df -h`, `docker info`) y anotalos en
  `docs/GILBERT.md`.
- Usá Gilbert para: servicios en docker (OpenMetadata, Postgres o MinIO si hacen falta, Airflow), ejecuciones largas de
  generación de datos, y como entorno productivo de la demo.
- NO DEBE borrar nada que ya exista en Gilbert. Todo lo tuyo va bajo `~/card-platform/` y en un compose propio.
- Si un puerto de Gilbert está ocupado, usá otro y anotalo en `docs/GILBERT.md`.

## Cuándo está terminado (global)

El trabajo está terminado cuando se cumplen las tres condiciones:
1. `make demo` levanta todo desde cero y muestra: datos generados → pipeline → conciliación → API y consola → catálogo
   → tablero de agentes → reporte del Juez en PASS.
2. `make test` en verde y `make verify` en PASS.
3. `docs/ESTADO.md` al día.

## Preguntas abiertas
- "Commits chicos y frecuentes": [VALUE NEEDED: tamaño máximo o frecuencia de un commit].
- "Después de 3 intentos": el original dice "~3 intentos". [VALUE NEEDED: ¿3 exactos?]
- "Una pantalla": [VALUE NEEDED: cantidad máxima de líneas de una spec].
- Ejemplo de salida de `docs/ESTADO.md` al cortar (regla T4 del perfil `prompts`): [VALUE NEEDED: ejemplo].
- ¿Hay que leer `TERMS.md` antes de escribir prosa? El original no lo pide.
