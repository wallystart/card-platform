# Términos

Un término por concepto (regla W1 de RB-100). La prosa del repo está en español; el código, en inglés (regla L2).
Usa la columna `es` en la prosa y la columna `Code` en el código. NO DEBE usar en la prosa las palabras de la columna
`Not` para ese concepto. El Juez cuenta las specs que las usan (chequeo de gobierno G3).

| Concept | es | en | Code | Not |
|---|---|---|---|---|
| Usuario con al menos una compra aprobada y no reversada en los últimos 30 días al corte y con su tarjeta no bloqueada. Una sola definición. | cliente activo | active customer | macro `is_active_customer`, `dim_customer.is_active` | usuario activo, cliente vigente |
| Una tabla, un modelo, una métrica o un tablero del catálogo. | activo del catálogo | catalog asset | `assets`, `fqn` | asset |
| La respuesta del emisor a un pedido de autorización: aprobada o rechazada. Una por `auth_id`. | autorización | authorization | `auth_id`, `auth_request`, `auth_response` | auth |
| Una autorización y lo que le sigue: presentación, liquidación y estado. Una fila por `auth_id`. | transacción | transaction | `silver.transactions`, `recon_transactions` | movimiento |
| Lo que la red informa que el comercio cobró, en el archivo diario de la red. Puede diferir de la autorización y llegar tarde. | presentación | presentment | `presentment_id`, `silver.presentments` | presentment, clearing, cobro de la red |
| El pago neto entre la red y el emisor por lote y moneda: CSV fiat o transferencia USDC. | liquidación | settlement | `silver.settlements`, `silver.usdc_transfers` | settlement, pago de la red |
| Las presentaciones de un día y una moneda de facturación. Unidad de la liquidación. | lote | batch | `batch_id` | batch |
| El vínculo que el conciliador establece entre una presentación y una autorización, con su regla y su score. | emparejamiento | match | `recon_matches` | match, matching, "se concilian" para un vínculo |
| Una transacción cuya autorización, presentación y liquidación coinciden. | conciliada | reconciled | estado `SETTLED` | matcheada, cuadrada, cerrada |
| Lo que el conciliador marca para que alguien lo resuelva: tipo, monto en riesgo, antigüedad, evidencia, acción sugerida. | excepción | exception | `recon_exceptions`, estado `EXCEPTION_<tipo>` | anomalía (para lo que marca el conciliador), diferencia (como nombre de la excepción) |
| Una excepción de un tipo con plata en juego. Su propuesta queda en `pendiente_humano`. | excepción monetaria | monetary exception | `MONETARY` | excepción de plata, diferencia de plata |
| Lo que el generador inyecta a propósito y etiqueta en la verdad. El conciliador no la lee. | anomalía | anomaly | `lake/_truth/anomalies.parquet` | excepción (para lo que inyecta el generador) |
| Un aviso que la ingesta deja en el ledger para un agente. No es una excepción. | alerta | alert | `events` del ledger | excepción (para un aviso) |
| La diferencia de plata abierta en una excepción, en su moneda y en USD. | monto en riesgo | amount at risk | `amount_at_risk_minor`, `amount_at_risk_usd_minor` | plata en riesgo |
| El estado de una propuesta o tarea que espera la decisión de una persona. Ningún agente la cierra. | `pendiente_humano` | pending human | `pendiente_humano` | requiere humano, aprobación humana, decide un humano |
| Las reglas sintéticas de un mercado: moneda, régimen de FX, inflación, cuotas, métrica de costo, tope de tasa, KYC, liquidación. | playbook de mercado | market playbook | `MarketPlaybook`, `playbooks/markets/*.yaml` | reglas del mercado, playbook de cada mercado |
| La forma de dar crédito de un cliente global: producto, pricing, política de crédito, cuotas, cobranza, países. | playbook de cliente | client playbook | `ClientPlaybook`, `playbooks/clients/*.yaml` | playbook global, playbook del cliente |
| La configuración resuelta de un cliente en un país (playbook de cliente ∩ playbook de mercado), con sus conflictos. | programa | program | `ProgramConfig`, `playbooks/resolved/<cliente>_<país>.yaml` | configuración de programa, config de programa, programa resuelto |
| Un conflicto de severidad `block`: deja el programa en `blocked` hasta que decide una persona. | conflicto `block` | block conflict | `severity="block"`, `status="blocked"` | bloqueo (solo) |
| La acción que impide usar una tarjeta (consola, API o cobranza). | bloqueo de tarjeta | card block | `card_blocked` | bloqueo (solo) |
| Estado vivo de un agente con una tarea en `blocked` o `pendiente_humano`. | agente bloqueado | blocked agent | estado `bloqueado` | bloqueo (solo) |
| El agente de solo lectura que juzga con evidencia y da PASS o FAIL. | Juez | Judge | `cardplat.verifier`, agente `Juez` | verificador |
| Los chequeos del Juez al cierre de cada día de negocio en `make day`: V2, V3, V5 diario, V6 y G1. | verificación diaria | daily verification | `Juez.handle`, `runs/days/<día>/juez_intento<n>.md` | verificación (sola) |
| Todos los chequeos del Juez: V1 a V6 y gobierno. | verificación completa | full verification | `make verify`, `runs/verify/` | verificación (sola) |
| Quién responde por un activo del catálogo, un contrato, una métrica o una tarea. | dueño | owner | `owner` | owner (en la prosa), responsable |
| La fecha que procesa una ejecución. En Airflow es la fecha lógica. | día de negocio | business day | `day`, `DAY=`, `ds` | fecha de negocio, día (solo) |
| Una vez que corre el pipeline o el equipo de agentes, con su `run_id` y su evidencia en `runs/`. | ejecución | run | `run_id`, `runs/` | corrida, run |
| El reemplazo estable del PAN que genera el token vault antes de bronze. | token de tarjeta | card token | `pan_token`, `TokenVault` | token (solo) |
| La credencial que da `POST /token` a un cliente de la API. | token de acceso | access token | `access_token` | token (solo) |
| La unidad de texto que cuenta el gateway de modelos para el costo. | tokens del modelo | model tokens | `tokens_in`, `tokens_out` | token (solo) |
| La comisión que la red descuenta por presentación (sintética: 1.5% del monto facturado de la presentación). | comisión de intercambio | interchange fee | `interchange_fee_minor`, `fees_minor` | fee, fees |
| Un agente de Claude Code que construye el proyecto y registra en el ledger. No opera el día de negocio. | subagente de construcción | build subagent | `.claude/agents/*.md` | agente (solo) |
