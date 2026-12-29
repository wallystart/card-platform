# RB-100 paso 1 — modo `terms`

Alcance: `specs/`, `docs/`, `CLAUDE.md`, `.claude/agents/`, `metrics/dictionary.yaml` y las descripciones de los modelos dbt (`dbt/models/*/schema.yml`). Conteo por expresión regular, sin distinguir mayúsculas; cada ubicación se confirmó en su línea.

| Concept | Proposed term | Other names (uses) | Where |
|---|---|---|---|
| Lo que el conciliador marca y deja para resolver | excepción | diferencia (15) | excepción: `specs/E11-S1-tablero-agentes.md:13`, `specs/E11-S2-roi.md:7`. diferencia: `specs/E1-S4-escenarios.md:12`, `specs/E5-S2-match-auth-presentacion.md:16` |
| La presentación de la red | presentación | presentment (en prosa) (4), clearing (2) | presentación: `specs/E2-S3-archivos-red.md:1`, `specs/E2-S7-anomalias.md:12`. presentment (en prosa): `specs/E4-S1-silver.md:7`, `metrics/dictionary.yaml:30`. clearing: `docs/CONTEXTO.md:67` |
| El pago neto de la red por lote y moneda | liquidación | settlement (en prosa) (5), liquidado (4) | liquidación: `specs/E2-S3-archivos-red.md:1`, `specs/E2-S4-usdc.md:1`. settlement (en prosa): `specs/E4-S1-silver.md:8`, `docs/CONTEXTO.md:67`. liquidado: `specs/E9-S2-dinero.md:9`, `docs/BLOQUEOS.md:13` |
| El vínculo presentación ↔ autorización | emparejamiento | match (14), matching (5), conciliar (por un vínculo) (1) | match: `specs/E5-S2-match-auth-presentacion.md:9`, `specs/E5-S6-conciliador-no-adivina.md:4`. matching: `specs/E5-S2-match-auth-presentacion.md:1`, `specs/E5-S3-match-liquidacion.md:1`. conciliar (por un vínculo): `specs/E5-S2-match-auth-presentacion.md:13` |
| El agente verificador y sus chequeos | Juez | verificador (17) | Juez: `specs/E10-S2-airflow.md:22`, `specs/E11-S1-tablero-agentes.md:8`. verificador: `specs/E5-S4-excepciones.md:11`, `docs/CONTEXTO.md:85` |
| Quién responde por un activo, una tarea o un dominio | dueño | dueño (5) | owner: `specs/E10-S2-airflow.md:18`, `specs/E10-S3-manifiesto-dominio.md:7`. dueño: `specs/E10-S2-airflow.md:11`, `specs/E3-S1-contratos.md:4` |
| Una ejecución del pipeline o del equipo de agentes | ejecución | corrida (31) | corrida: `specs/E0-S2-manifiesto.md:1`, `specs/E0-S3-gilbert.md:4`. ejecución: `specs/E8-S6-corrida-diaria.md:19`, `docs/GILBERT.md:51` |
| El grupo de presentaciones de un día y una moneda | lote | batch (6) | lote: `specs/E2-S3-archivos-red.md:8`, `specs/E2-S4-usdc.md:7`. batch: `specs/E2-S4-usdc.md:7`, `docs/CONTEXTO.md:31` |
| Una transacción cuya autorización, presentación y liquidación coinciden | conciliada | SETTLED (6) | conciliado/a: `specs/E4-S4-metricas-confianza.md:8`, `specs/E9-S2-dinero.md:8`. SETTLED: `specs/E5-S1-estados.md:7`, `docs/DEMO.md:20` |
| El estado de una propuesta que espera a una persona | pendiente_humano | requiere humano (1), aprobación humana (1), decide un humano (1) | pendiente_humano: `specs/E10-S2-airflow.md:13`, `specs/E11-S1-tablero-agentes.md:8`. requiere humano: `specs/E1-S3-resolvedor.md:8`. aprobación humana: `specs/E1-S3-resolvedor.md:20`. decide un humano: `specs/E5-S6-conciliador-no-adivina.md:5` |
| Una configuración por cliente y país | programa | ProgramConfig (2), configuración de programa (3) | programa: `specs/E1-S3-resolvedor.md:8`, `specs/E1-S4-escenarios.md:4`. ProgramConfig: `specs/E1-S3-resolvedor.md:7`. configuración de programa: `specs/E9-S7-gobierno.md:7`, `docs/CONTEXTO.md:107` |
| Usuario activo según la macro única | cliente activo | activo (del catálogo) (4) | cliente activo: `specs/E4-S3-gold.md:7`, `specs/E7-S2-metadata.md:4`. activo (del catálogo): `specs/E7-S2-metadata.md:11`, `specs/E9-S7-gobierno.md:7` |
| Una excepción con plata en juego | excepción monetaria | excepción de plata (3), diferencia de plata (3) | excepción monetaria: `specs/E5-S4-excepciones.md:15`, `docs/DECISIONES.md:17`. excepción de plata: `specs/E8-S6-corrida-diaria.md:13`, `specs/E9-S2-dinero.md:13`. diferencia de plata: `docs/DEMO.md:28`, `docs/ESTADO.md:78` |
| Las reglas de un mercado | playbook de mercado | reglas del mercado (4), playbook de cada mercado (1) | playbook de mercado: `specs/E1-S1-playbook-mercado.md:1`, `docs/CONTEXTO.md:107`. reglas del mercado: `specs/E1-S3-resolvedor.md:4`, `specs/E9-S7-gobierno.md:4`. playbook de cada mercado: `docs/CONTEXTO.md:99` |
| La fecha que procesa una ejecución | día de negocio | fecha de negocio (5) | día de negocio: `specs/E10-S1-corrida-programada.md:4`, `specs/E10-S2-airflow.md:4`. fecha de negocio: `specs/E0-S2-manifiesto.md:7`, `specs/E10-S2-airflow.md:5` |
| La comisión que cobra la red por presentación | comisión de intercambio | intercambio (1) | fee: `specs/E2-S3-archivos-red.md:8`, `docs/CONTEXTO.md:127`. intercambio: `specs/E2-S3-archivos-red.md:8` |
| La forma de dar crédito de un cliente global | playbook de cliente | playbook global (1) | playbook de cliente: `specs/E1-S2-playbook-cliente.md:1`, `specs/E1-S3-resolvedor.md:4`. playbook global: `docs/CONTEXTO.md:98` |

Grupos con un nombre en el repo y dos significados (prueba de los dos lectores, no son grupos de sinónimos):

| Nombre | Significados | Where |
|---|---|---|
| activo | cliente activo / activo del catálogo | cliente activo: `specs/E4-S3-gold.md:7`, `specs/E7-S2-metadata.md:4`. activo del catálogo: `specs/E7-S2-metadata.md:11`, `specs/E9-S7-gobierno.md:7` |
| token (24) | token de tarjeta / token de acceso de la API / tokens del modelo | `specs/E3-S2-token-vault.md:1`, `specs/E5-S2-match-auth-presentacion.md:7`, `specs/E6-S1-api.md:7`, `specs/E8-S3-runtime.md:7` |
| bloqueo / bloqueado | bloqueo de tarjeta (`card_blocked`) / conflicto `block` de un programa (`blocked`) / agente bloqueado (estado vivo) | `specs/E6-S1-api.md:7`, `specs/E1-S3-resolvedor.md:8`, `specs/E1-S3-resolvedor.md:20`, `specs/E8-S2-estado-vivo.md:8` |
| verificación | verificación diaria (Juez en `make day`) / verificación completa (`make verify`) | `specs/E8-S6-corrida-diaria.md:13`, `specs/E10-S1-corrida-programada.md:9` |
| anomalía / excepción | lo que inyecta el generador / lo que marca el conciliador | `specs/E2-S7-anomalias.md:1`, `specs/E5-S4-excepciones.md:7` |

71 files opened, 0 code files searched for comments only, 0 files skipped, 7 files out of scope (other formats, not in skipped folders), 22 groups found (17 grupos de sinónimos y 5 nombres con dos significados).

- Fuera de alcance: `docs/openapi.json` (generado) y las 6 capturas de `docs/img/`.
- El alcance no incluye `src/`: los comentarios y docstrings del código son el paso 10.

## Otras observaciones

- "alerta" (`specs/E3-S3-ingesta-bronze.md`, `specs/E10-S1-corrida-programada.md:18`) no es una excepción: es un evento del ledger para un agente (Lupa) o un aviso por email. Va como término propio.
- `specs/E5-S2-match-auth-presentacion.md:13` dice "se concilian por heurística" para un emparejamiento; `conciliado` en el glosario (`src/cardplat/catalog/build.py:43`) es el estado `SETTLED`.
- `specs/E5-S2-match-auth-presentacion.md:19` deja fuera de alcance las presentaciones parciales múltiples; `specs/E5-S6-conciliador-no-adivina.md:10` las cubre (como `AMBIGUOUS`).
- `docs/CONTEXTO.md:93` habla de "Seis familias" del verificador y la tabla del README tiene 7 filas (V1–V6 más gobierno).
