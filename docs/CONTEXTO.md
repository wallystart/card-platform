# Contexto: por qué este proyecto tiene esta forma

Este archivo junta (1) el contexto de dominio, tomado de material público de Pomelo (blog, documentación de APIs,
charlas), (2) la hipótesis de diseño, (3) la referencia del "equipo de agentes con roles" y (4) el caso que se simula.
Sirve para tomar decisiones de diseño coherentes; no hace falta implementarlo todo.

---

## 1. Contexto de dominio: lo público de Pomelo (dic 2026)

**Negocio**
- Infraestructura de pagos: emisión y procesamiento de tarjetas (prepaga, débito, crédito), motor de crédito,
  tokenización, prevención de fraude, contracargos con IA, lealtad, gastos corporativos. Tecnología y procesamiento
  propios. 8 mercados LatAm + clientes de EE.UU., Reino Unido, Canadá y China. ~USD 100M de ingresos anualizados
  (dic 2026). Próximo: pagos en tiempo real (RTP) como riel propio, Panamá y Puerto Rico.
- **Global Card** (jun 2026): tarjetas Visa/Mastercard en 150+ países desde una sola integración, con
  conciliación centralizada, gestión de colateral y liquidación unificada en **USD o USDC**.
- Mastercard (jun 2026) y Visa ya liquidan en stablecoins (USDC, etc.), con ciclos intradía y de fin de semana.
- Pagos agénticos: primera compra con tarjeta Pomelo tokenizada desde ChatGPT (abr 2026).

**APIs (developers.pomelo.la)**
- OAuth2 client-credentials. Cards (crear física/virtual, bloquear, estados), Transactions (búsqueda por
  usuario/tarjeta/fecha/estado), Users/KYC, cuentas, transferencias, autorizador en tiempo real, webhooks
  (transacciones procesadas/reversadas, pausa de línea de crédito), sandbox.
- **Conciliación: dos archivos CSV diarios por SFTP.** Diferencias de conciliación → Pomelo pide un ajuste vía el
  endpoint de *Adjustments* del cliente. También existe la conciliación de red (presentaciones de comercios).
- Dashboard para operar: ver transacciones en tiempo real, bloquear tarjetas, transacciones manuales
  (lo usan equipos de operaciones / atención).

**Datos (blog de Pomelo y caso publicado por AWS)**
- DMS CDC → Kinesis → EMR/PySpark streaming (micro-batches) → S3 Parquet + Delta → Airflow en Kubernetes → Glue
  Catalog → Athena → Tableau/Superset. Data lake PCI-DSS sobre S3. Active-active us-east-1/us-west-2.
- **Catálogo con IA (blog de Pomelo, abr 2026):** OpenMetadata como base + MCP para operar el catálogo en
  lenguaje natural. Todas las tablas catalogadas, owner por activo, dominios (Transacciones, Fraude, Lending,
  Logistics), glosario y definiciones alineadas, linaje end-to-end a nivel columna ("si cambio esto, ¿qué rompo?").
  Por MCP: chequear calidad, ver impacto, crear validaciones, mejorar docs, definir métricas.
  Señales de alarma que citan: **tres definiciones de "cliente activo"**, miedo a cambiar schemas, docs en las que
  nadie confía.

**Cómo trabajan (charlas y posts públicos, 2025-2026)**
- AI-Gateway propio: 100% del uso de IA pasa por ahí (modelos, costos, ambientes). Productos nuevos "MCP-first".
- Equipos de 3-4 personas + agentes ("micro-squads"). Los ingenieros pasan a **diseñar sistemas de agentes**:
  definen specs, diseñan agentes, ponen contexto y **reglas de validación**.
- Flujo: necesidad de negocio → definición de producto → **spec funcional** → definición técnica. SDD como
  consecuencia de trabajar con IA, no como metodología formal.
- "El cuello de botella pasó de construir a revisar": producen más de lo que pueden revisar.
- Agentes: Discovery (detecta procesos repetitivos y propone código), **Reviewers** (en cada push revisan tests, logs,
  docs y seguridad, buscan casos no contemplados), **Product Agents** (CX, integraciones, conciliación, onboarding).
  Comunicación A2A con "Agent Cards" en un registro compartido.
- Métricas que publican: throughput de ingeniería 6x en 12 meses, time-to-delivery 3,2x.
- Entrevistas públicas: agentes con nombre en el organigrama y ROI medido, "más allá de LatAm, más allá de la
  tarjeta", playbooks para entrar en mercados con inflación y restricciones cambiarias.

## 2. Hipótesis de diseño

**Hipótesis:** Global Card (multimoneda, 150 jurisdicciones, liquidación USDC on-chain) fuerza a pasar de
"datos extraídos" (CDC de bases operativas) a **"datos publicados"** (eventos como producto con contrato).

**Principio:** *No refundar la plomería. Refundar el contrato.*

Siete decisiones:
1. Eventos con contrato versionado (registry de schemas). Doble carril: CDC legacy + contratos para lo nuevo.
2. Retención larga del stream para replay (no migrar a Kafka por migrar).
3. Delta se queda, con metadata compatible Iceberg.
4. Medallion por dominios; **tokenización antes de bronze** (el PAN nunca entra al lakehouse → fuera de alcance PCI).
5. dbt entre Silver y Gold → linaje al catálogo, **una sola definición de "cliente activo"**.
6. **Conciliación como capa de primera clase:** autorización interna ↔ archivos de clearing/settlement de la red ↔
   liquidación on-chain USDC; máquina de estados por transacción; detección de diferencias; dedupe por event_id entre
   regiones.
7. Plataforma como producto interno: un **manifiesto declarativo** provisiona un dominio de datos (prefijos, base,
   permisos, esqueleto dbt, DAG templado, entrada de catálogo, tests de calidad).

## 3. Referencia del equipo de agentes (post de LinkedIn, "mini agencia de datos")

Orquestador + subagentes por rol (Data Engineer, Data Quality, Analyst, Scientist) coordinados por **tablas de
estado**; ingesta, tests y transformaciones **deterministas** (la IA orquesta y resuelve ambigüedad); calidad con
correcciones registradas y **"frenar y preguntar cuando hay plata"**; diccionario de métricas; dashboard con el SQL y
la confianza de cada número; **tablero de agentes: si están trabajando o durmiendo, cuánto produjeron, si
completaron sus tareas**.
Preguntas abiertas de ese enfoque que este proyecto intenta responder: schema drift, correcciones retroactivas, qué
decide el agente vs qué es regla, cómo se calcula la confianza, evals, costo en tokens, seguridad.

Patrones de los que se nutre también: proyectos previos de migración con agentes (orquestador con logs estructurados, manifiesto de corrida,
checkpoint/resume, quality gates, datos sintéticos regenerados por agente, ledger JSON entre coordinador y
subagentes sin estado), verificador tipo BMW Agents (verifica el resultado contra la instrucción original y dispara
re-planificación), write-audit-publish.

**Métricas de ROI: nada de "horas ahorradas".** Solo métricas que salen de logs del sistema:
tareas completadas por período con el mismo headcount, lead time (spec→merge, excepción→resolución), excepciones
abiertas y su antigüedad, tasa de aprobación del verificador al primer intento, retrabajo, costo (tokens + cómputo)
por tarea, precisión/recall del conciliador contra ground truth.

## 4. El caso a simular

### Escenario
Una super-app de delivery **global** (ficticia: **QuickBite**, casa matriz fuera de LatAm) quiere ofrecer **crédito
para consumos dentro de su app** (tarjeta virtual con línea de crédito + cuotas) a usuarios de varios países, sobre la
infraestructura del emisor/procesador. Trae **su playbook global** (cómo hace underwriting, estados de cuenta,
pricing, cobranza) y hay que **encajarlo** en los **playbooks de cada mercado** (AR con inflación alta y controles
cambiarios activables, MX, CO, BR) y en la **Global Card** (USD/USDC) para los países sin emisión local.

> Nota: esto se inspira en movidas reales de super-apps de delivery hacia crédito (por ejemplo, el negocio de
> créditos de una app de delivery LatAm y sus tarjetas co-branded con Visa y bancos). No hay confirmación pública de
> un acuerdo con Pomelo: el caso es ficticio a propósito.

### Qué tiene que salir del sistema
1. **Resolución de playbooks:** playbook de cliente ∩ playbook de mercado → configuración de programa por país, con
   **conflictos detectados** (p. ej. cliente quiere precios en USD en un mercado con control cambiario; cliente usa
   APR y el mercado exige otra métrica de costo; cuotas sin interés obligatorias por usos y costumbres).
2. **Datos sintéticos realistas** del ciclo completo: alta de usuarios/KYC, emisión de tarjetas, autorizaciones,
   reversas, clearing/presentaciones de la red (con diferencias reales: propinas, FX, presentaciones tardías o
   duplicadas), liquidación fiat y USDC, líneas de crédito, cuotas, pagos, mora, bloqueos desde consola/call center.
3. **Conciliación de 3 vías** con máquina de estados y excepciones accionables.
4. **API + consola de operaciones** (lo que usaría un call center: buscar usuario, ver tarjeta, bloquear, ver estado
   de conciliación de una transacción).
5. **Catálogo** con dominios, owners, glosario (una sola definición de "cliente activo"), linaje.
6. **Equipo de agentes con nombre y rol**, su ledger y tablero (trabajando / ocioso / dormido / bloqueado, tareas
   completadas, costo), y **el verificador** al final del flujo.

### Qué verifica el verificador
El verificador es un agente/proceso **independiente y de solo lectura**: no arregla, juzga con evidencia.
Devuelve `PASS` / `FAIL` + evidencia por chequeo. Seis familias:

| # | Familia | Pregunta | Cómo |
|---|---|---|---|
| V1 | **Spec ↔ tests** | ¿Cada criterio de aceptación tiene test y pasa? | Parsea `specs/`, busca `test_<id>_acN`, corre pytest |
| V2 | **Conservación del dinero** | ¿Cierra la plata? | Autorizado aprobado − reversas = presentado + pendiente ± diferencias explicadas, por moneda y día; liquidado = presentado neto de fees |
| V3 | **Seguridad del dato** | ¿Hay PAN o PII donde no debe? | Escaneo Luhn + regex en todo `lake/`, logs y outputs de agentes |
| V4 | **Idempotencia y reproducibilidad** | ¿Correr dos veces da lo mismo? | Re-ejecuta un día con la misma semilla y compara hashes de Gold |
| V5 | **Calidad del conciliador** | ¿Encuentra lo que hay que encontrar? | Precisión y recall por tipo de anomalía contra `lake/_truth/` (umbral ≥ 0,98 / ≥ 0,95) |
| V6 | **Afirmaciones de agentes** | ¿Lo que el agente dice que hizo, existe? | Cruza cada "done" del ledger con artefactos (archivo, commit, fila, test). Detecta "terminé" sin evidencia |

Más dos chequeos de gobierno: catálogo completo (todo activo Gold con owner, descripción, término de glosario y
linaje) y configuraciones de programa válidas contra las reglas del mercado.
Si da `FAIL`, el orquestador re-planifica (máx. 2 vueltas) y si sigue fallando lo escala a `pendiente_humano`.
