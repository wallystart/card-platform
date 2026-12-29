# RB-100 paso 3 — modo `rewrite` sobre `specs/`

Perfil `docs`, prosa en español. Los IDs `AC-n` no cambiaron (verificado: misma lista de `AC-n` en el mismo orden en cada spec).
Estados: `kept`, `clarified` (mismo requisito con palabras exactas) u `open question`. Ningún requisito quedó `missing`, `changed`, `weakened`, `strengthened` ni `new`.

## `E0-S1-esqueleto.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Entrada única con un comando | Por qué | kept |
| 2 | uv + pyproject + Makefile con 7 objetivos | Qué, viñeta 1 | kept |
| 3 | Ruff + pytest + .gitignore de lake/ state/ runs/*.parquet | Qué, viñeta 2 | kept |
| 4 | AC-1 clon limpio, make setup && make test, código 0 | AC-1 | kept |
| 5 | AC-2 Makefile con los 7 objetivos | AC-2 | kept |
| 6 | Fuera de alcance: CI remoto | Fuera de alcance | kept |

## `E0-S2-manifiesto.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Registro de cada corrida para reproducibilidad y auditoría | Por qué | kept |
| 2 | manifest.json con 8 campos | Qué, viñeta 1 | kept |
| 3 | Logs JSON, una línea por evento | Qué, viñeta 2 | kept |
| 4 | AC-1 misma semilla → mismos conteos por tabla | AC-1 | kept |
| 5 | AC-2 todos los campos y duración por etapa | AC-2 | kept |
| 6 | AC-3 cada línea del log es JSON válido | AC-3 | kept |
| 7 | Fuera de alcance: checkpoint/resume | Fuera de alcance | kept |

## `E0-S3-gilbert.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Gilbert como entorno productivo, acceso sin contraseña | Por qué | kept |
| 2 | Clave SSH, relevamiento en GILBERT.md, carpeta ~/card-platform/ | Qué, 3 viñetas | kept |
| 3 | AC-1 ssh BatchMode sale 0; se saltea fuera de la red | AC-1 | kept |
| 4 | AC-2 GILBERT.md con CPU, RAM, disco, puertos, decisión | AC-2 | kept |
| 5 | Fuera de alcance: hardening | Fuera de alcance | kept |
| 6 | (nuevo) salto en Gilbert | `docs/PREGUNTAS_ABIERTAS.md` | open question |

## `E1-S1-playbook-mercado.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Mercado = configuración validada | Por qué | kept |
| 2 | YAML por mercado con pydantic, valores sintéticos comentados | Qué, viñeta 1 | kept |
| 3 | AR, MX, CO, BR, GLOBAL + CL y PE sin emisión local | Qué, viñeta 2 | clarified |
| 4 | AC-1 campo inválido → mensaje con archivo y campo | AC-1 | kept |
| 5 | AC-2 5 mercados validan y dicen sintético | AC-2 | kept |
| 6 | Fuera de alcance: regulación real | Fuera de alcance | kept |

## `E1-S2-playbook-cliente.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Leer y validar el playbook del cliente como un mercado | Por qué | kept |
| 2 | YAML con 8 grupos de campos | Qué | kept |
| 3 | AC-1 QuickBite valida con países objetivo | AC-1 | kept |
| 4 | AC-2 campo desconocido falla | AC-2 | kept |
| 5 | Fuera de alcance: más de un producto | Fuera de alcance | kept |

## `E1-S3-resolvedor.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Detectar el choque cliente-mercado antes de emitir | Por qué | kept |
| 2 | resolve → ProgramConfig remediado + conflictos con código y severidad | Qué, viñeta 1 | kept |
| 3 | block → programa blocked, requiere humano; salida en resolved/ | Qué, viñeta 2 | clarified |
| 4 | AC-1 AR controlled + USD → block y blocked | AC-1 | kept |
| 5 | AC-2 sin emisión local → GLOBAL, USD, USDC | AC-2 | kept |
| 6 | AC-3 hypothesis: costo nunca supera el tope | AC-3 | kept |
| 7 | AC-4 YAML por país + conflicts.json | AC-4 | kept |
| 8 | Fuera de alcance: aprobación humana de bloqueos | Fuera de alcance | clarified |

## `E1-S4-escenarios.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Mostrar qué cambia por programa | Por qué | kept |
| 2 | 4 escenarios en scenarios/*.yaml | Qué, viñeta 1 | kept |
| 3 | Serie diaria FX e inflación que consume el generador | Qué, viñeta 2 | kept |
| 4 | AC-1 diff por escenario; los que tienen cambios reales, ≥1 diferencia | AC-1 | clarified |
| 5 | AC-2 devaluación salta ≥ 29% | AC-2 | kept |
| 6 | AC-3 cepo_on: conflicto solo después del día 3 | AC-3 | kept |
| 7 | Fuera de alcance: escenarios encadenados | Fuera de alcance | kept |

## `E10-S1-corrida-programada.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Producción sin botón | Por qué | kept |
| 2 | gilbert-deploy copia, instala, genera (instala el cron) | Qué, viñetas 1-2 | clarified |
| 3 | Cron corre gilbert_day.sh → agents.day; verificación completa al final | Qué, viñeta 2 | kept |
| 4 | gilbert-sync trae runs y ledger | Qué, viñeta 3 | kept |
| 5 | AC-1 próximo día, inicio o DONE | AC-1 | kept |
| 6 | AC-2 crontab con la corrida y ledger con días; se saltea | AC-2 | kept |
| 7 | Fuera de alcance: systemd y email | Fuera de alcance | kept |
| 8 | (nuevo) ¿línea activa o presente? | `docs/PREGUNTAS_ABIERTAS.md` | open question |

## `E10-S2-airflow.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Orquestador con reintentos, historial, reproceso | Por qué | kept |
| 2 | DAG de plataforma desde domains con 5 etapas | Qué, viñeta 1 | kept |
| 3 | Fecha lógica = día de negocio; horizonte | Qué, viñeta 2 | kept |
| 4 | Paso del agente dueño en el ledger | Qué, viñeta 3 | kept |
| 5 | Reintentos, 3 callbacks, falla final → pendiente_humano | Qué, viñeta 4 | kept |
| 6 | Airflow 3 LocalExecutor en Gilbert | Qué, viñeta 5 | kept |
| 7 | AC-1 DAG en serie, dbt_<dominio> con owner, reintentos, callbacks, sin código | AC-1 | kept |
| 8 | AC-2 mismo hash que make day; ledger por agente | AC-2 | kept |
| 9 | AC-3 falla ≠ 0; retry evento; falla evento + propuesta | AC-3 | kept |
| 10 | Fuera de alcance: SLA, Celery, triggerer, mail | Fuera de alcance | kept |

## `E10-S3-manifiesto-dominio.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Dominio con un archivo | Por qué | kept |
| 2 | Manifiesto provisiona 5 cosas + tarea en el DAG | Qué | kept |
| 3 | AC-1 fraude.yaml crea todo y el DAG, sin Python | AC-1 | clarified |
| 4 | AC-2 modelos construidos y catalogados con owner y dominio | AC-2 | kept |
| 5 | Fuera de alcance: permisos | Fuera de alcance | kept |

## `E11-S1-tablero-agentes.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Ver si trabajan y cuánto producen | Por qué | kept |
| 2 | Tarjeta con estado, tarea, completadas hoy/semana, costo | Qué, viñeta 1 | clarified |
| 3 | PASS al primer intento, Gantt, cola pendiente_humano | Qué, viñeta 2 | kept |
| 4 | AC-1 tarjeta por agente; PASS desde verifications | AC-1 | kept |
| 5 | AC-2 AppTest sin excepciones con métricas y cola | AC-2 | clarified |
| 6 | Fuera de alcance: autenticación | Fuera de alcance | kept |

## `E11-S2-roi.md`

Sin hallazgos en el paso 2: sin cambios.

## `E11-S3-tablero-negocio.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | KPIs con origen y confianza | Por qué | kept |
| 2 | KPIs con SQL y confianza | Qué, viñeta 1 | kept |
| 3 | AR nominal vs real, conciliación, escenarios con diff | Qué, viñeta 2 | kept |
| 4 | AC-1 SQL y confianza, seis programas | AC-1 | kept |
| 5 | AC-2 devaluación salta, diff de línea, pestaña renderiza | AC-2 | kept |
| 6 | Fuera de alcance: escenarios desde la UI | Fuera de alcance | kept |

## `E2-S1-entidades.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Entidades creíbles | Por qué | kept |
| 2 | Usuarios, cuentas, tarjetas, comercios; semilla; volumen por parámetro | Qué, 3 viñetas | kept |
| 3 | AC-1 N usuarios/cuentas/tarjetas y moneda del programa resuelto | AC-1 | kept |
| 4 | AC-2 sin emisión local → factura en USD | AC-2 | kept |
| 5 | Fuera de alcance: altas y bajas durante la ventana | Fuera de alcance | clarified |

## `E2-S2-autorizaciones.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Autorizador como primera fuente de verdad | Por qué | kept |
| 2 | 4 tipos de evento | Qué, viñeta 1 | kept |
| 3 | Montos en unidad mínima, monedas, FX, picos, cuotas | Qué, viñeta 2 | kept |
| 4 | JSONL por día y región | Qué, viñeta 3 | kept |
| 5 | AC-1 request ↔ response por auth_id, montos enteros | AC-1 | kept |
| 6 | AC-2 franjas 12-14 y 20-22 > 7-9 | AC-2 | clarified |
| 7 | Fuera de alcance: ISO 8583 real | Fuera de alcance | kept |

## `E2-S3-archivos-red.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Red: presentaciones y liquidación, segunda fuente | Por qué | kept |
| 2 | CSV de presentaciones con PAN de prueba, T+0..T+3, algunas tardías | Qué, viñeta 1 | clarified |
| 3 | CSV de liquidación neta: bruto, fees, neto | Qué, viñeta 2 | kept |
| 4 | AC-1 bruto y fees cierran salvo settlement_short | AC-1 | kept |
| 5 | AC-2 presentación normal entre T+0 y T+3 | AC-2 | kept |
| 6 | Fuera de alcance: formatos reales Visa/Mastercard | Fuera de alcance | kept |

## `E2-S4-usdc.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | USDC como tercera fuente para GLOBAL | Por qué | kept |
| 2 | Ledger mock con 5 campos por lote USD | Qué, viñeta 1 | kept |
| 3 | Algunas confirmaciones 1-2 días tarde | Qué, viñeta 2 | clarified |
| 4 | AC-1 una transferencia por lote, neto ×10⁴ salvo diff | AC-1 | kept |
| 5 | Fuera de alcance: blockchain real | Fuera de alcance | kept |

## `E2-S5-credito-cobranza.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Crédito: cartera y cobranza | Por qué | kept |
| 2 | Estados, cuotas, 5 tipos de pago, mora, posiciones, pausa + bloqueo por days_to_block | Qué, 4 viñetas | kept |
| 3 | AC-1 silver con estados, pagos, posiciones, tramos válidos, enteros | AC-1 | kept |
| 4 | AC-2 days_to_block → credit_line_paused + card_blocked | AC-2 | kept |
| 5 | AC-3 N cuotas suman exacto | AC-3 | kept |
| 6 | Fuera de alcance: punitorios | Fuera de alcance | kept |

## `E2-S6-ops-consola.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Ops del call center llegan al lake | Por qué | kept |
| 2 | 3 tipos de evento con actor y motivo | Qué | kept |
| 3 | AC-1 actor, motivo v1/v2, ajustes enteros con moneda | AC-1 | kept |
| 4 | Fuera de alcance: aprobación de ajustes | Fuera de alcance | kept |

## `E2-S7-anomalias.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Verdad para medir al conciliador | Por qué | kept |
| 2 | 12 tipos, tasa configurable, mínimo garantizado | Qué | clarified |
| 3 | AC-1 misma semilla → mismos archivos | AC-1 | kept |
| 4 | AC-2 conteos directos coinciden | AC-2 | kept |
| 5 | AC-3 Luhn: ningún PAN fuera de network | AC-3 | kept |
| 6 | AC-4 aparecen los 12 tipos | AC-4 | kept |
| 7 | Fuera de alcance: anomalías combinadas | Fuera de alcance | kept |

## `E2-S8-anomalias-ambiguas.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Lo difícil es lo ambiguo | Por qué | kept |
| 2 | 5 tipos con detail; uno por viñeta | Qué, viñeta 1 | kept |
| 3 | presentment_links solo para el Juez | Qué, viñeta 2 | kept |
| 4 | AC-1 cinco tipos con verdadera entre candidatos | AC-1 | kept |
| 5 | AC-2 gemelas idénticas, parciales suman, bordes a 1 y 2 | AC-2 | kept |
| 6 | Fuera de alcance: comercios o tarjetas distintos | Fuera de alcance | kept |

## `E3-S1-contratos.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Cada evento con dueño, esquema y política | Por qué | kept |
| 2 | JSON Schema por evento y por archivo | Qué, viñeta 1 | kept |
| 3 | auth_request v2 compatible; ops_event v2 incompatible | Qué, viñeta 2 | kept |
| 4 | registry.yaml con owner, dominio, compatibilidad, aceptada | Qué, viñeta 3 | kept |
| 5 | AC-1 versión aceptada cumple; ops_event v2 no cumple v1 | AC-1 | kept |
| 6 | AC-2 owner y dominio; una backward y una breaking | AC-2 | kept |
| 7 | Fuera de alcance: registry como servicio | Fuera de alcance | kept |

## `E3-S2-token-vault.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Tokenizar antes de bronze, fuera de PCI | Por qué | kept |
| 2 | HMAC con clave fuera del repo → token + BIN + últimos 4 | Qué, viñeta 1 | kept |
| 3 | Vault separado en state/vault.db | Qué, viñeta 2 | kept |
| 4 | AC-1 mismo PAN mismo token; otra clave otro token | AC-1 | kept |
| 5 | AC-2 sin PAN en bronze; token sin PAN | AC-2 | kept |
| 6 | Fuera de alcance: detokenización, HSM | Fuera de alcance | kept |

## `E3-S3-ingesta-bronze.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Bronze: copia fiel, validada, sin PAN | Por qué | kept |
| 2 | Valida, tokeniza, 5 columnas, Parquet por fecha | Qué, viñeta 1 | kept |
| 3 | Inválido → DLQ; drift → DLQ + alerta a Lupa | Qué, viñeta 2 | clarified |
| 4 | Idempotente, incremental, dedupe por event_id | Qué, viñeta 3 | kept |
| 5 | AC-1 re-ingesta no cambia conteos | AC-1 | kept |
| 6 | AC-2 drift → DLQ con motivo + alerta | AC-2 | kept |
| 7 | AC-3 event_id de dos regiones una vez + descarte | AC-3 | kept |
| 8 | Fuera de alcance: streaming | Fuera de alcance | clarified |

## `E3-S4-iceberg.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Snapshots para saber qué sabía el lake; compatible con Delta | Por qué | kept |
| 2 | bronze.presentments en Iceberg, snapshot por día | Qué | kept |
| 3 | AC-1 N snapshots y total de filas | AC-1 | kept |
| 4 | AC-2 time travel al primer día | AC-2 | kept |
| 5 | Fuera de alcance: reemplazar Parquet | Fuera de alcance | kept |

## `E4-S1-silver.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Una versión limpia por entidad | Por qué | kept |
| 2 | Modelos por dominio como Parquet (13 grupos) | Qué, viñeta 1 | kept |
| 3 | 4 tipos de test dbt | Qué, viñeta 2 | kept |
| 4 | AC-1 dbt build silver pasa y un Parquet por modelo | AC-1 | kept |
| 5 | AC-2 una fila por auth_id; reversadas REVERSED | AC-2 | kept |
| 6 | Fuera de alcance: installments y payments | Fuera de alcance | kept |

## `E4-S2-fx-inflacion.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Nominal vs real vs USD en AR | Por qué | kept |
| 2 | dim_fx_inflation con 4 campos; montos USD y real | Qué, viñeta 1 | kept |
| 3 | rpt_ar_nominal_vs_real por día y mes | Qué, viñeta 2 | kept |
| 4 | AC-1 nominal, real, USD; real < nominal después del día 1 | AC-1 | kept |
| 5 | AC-2 USD por programa = conversión por transacción | AC-2 | kept |
| 6 | Fuera de alcance: índices reales | Fuera de alcance | kept |

## `E4-S3-gold.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | KPIs con una definición por concepto | Por qué | clarified |
| 2 | 5 modelos gold; dim_customer con macro | Qué | kept |
| 3 | AC-1 cliente activo solo en dim_customer + test | AC-1 | kept |
| 4 | AC-2 owner, dominio, descripción, glosario; dinero entero | AC-2 | kept |
| 5 | Fuera de alcance: MetricFlow | Fuera de alcance | kept |

## `E4-S4-metricas-confianza.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Cada número con SQL y confianza calculada | Por qué | kept |
| 2 | dictionary.yaml con 5 campos | Qué, viñeta 1 | kept |
| 3 | Confianza = % calidad × % conciliadas | Qué, viñeta 2 | kept |
| 4 | AC-1 valor, SQL, owner, confianza en [0,1] = producto | AC-1 | kept |
| 5 | AC-2 filas fallidas → baja la confianza | AC-2 | kept |
| 6 | Fuera de alcance: intervalos estadísticos | Fuera de alcance | kept |

## `E5-S1-estados.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Cada transacción explica su etapa | Por qué | kept |
| 2 | Lista de estados | Qué, viñeta 1 | kept |
| 3 | Transiciones explícitas e historial | Qué, viñeta 2 | kept |
| 4 | AC-1 AUTHORIZED→PRESENTED→SETTLED aceptado | AC-1 | kept |
| 5 | AC-2 SETTLED/REVERSED → PRESENTED inválida | AC-2 | kept |
| 6 | AC-3 historiales válidos en recon_transactions | AC-3 | kept |
| 7 | Fuera de alcance: contracargos | Fuera de alcance | kept |

## `E5-S2-match-auth-presentacion.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Conciliar sin referencia y explicar por qué | Por qué | kept |
| 2 | Por referencia; heurística con 4 criterios; tolerancias propina y FX | Qué, viñetas 1-3 | kept |
| 3 | Cada match con regla y score | Qué, viñeta 4 | kept |
| 4 | AC-1 regla y score | AC-1 | kept |
| 5 | AC-2 sin referencia → heurística, ninguna huérfana | AC-2 | clarified |
| 6 | AC-3 propina → TIP; FX → FX | AC-3 | kept |
| 7 | Fuera de alcance: parciales múltiples | Fuera de alcance | clarified |

## `E5-S3-match-liquidacion.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Presentado no implica pagado | Por qué | clarified |
| 2 | Suma por lote/moneda/día vs CSV | Qué, viñeta 1 | kept |
| 3 | GLOBAL vs ledger USDC con tolerancia | Qué, viñeta 2 | kept |
| 4 | AC-1 neto menor → SETTLEMENT_SHORT con monto | AC-1 | kept |
| 5 | AC-2 AWAITING dentro, USDC_MISSING pasada la tolerancia | AC-2 | kept |
| 6 | Fuera de alcance: precio de mercado (1:1) | Fuera de alcance | kept |

## `E5-S4-excepciones.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Excepción accionable con 4 datos | Por qué | kept |
| 2 | recon_exceptions con 6 campos | Qué, viñeta 1 | kept |
| 3 | Ninguna acción monetaria automática; pendiente_humano; reporte | Qué, viñeta 2 | clarified |
| 4 | AC-1 precisión ≥ 0,98 y recall ≥ 0,95 por tipo | AC-1 | kept |
| 5 | AC-2 re-conciliar idéntico | AC-2 | kept |
| 6 | AC-3 tardía: MISSING antes, RESOLVED_LATE_ARRIVAL después | AC-3 | kept |
| 7 | AC-4 monetaria abierta en pendiente_humano; sin _truth | AC-4 | kept |
| 8 | Fuera de alcance: ejecutar ajustes | Fuera de alcance | kept |

## `E5-S5-backfill.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Reprocesar sin duplicar ni mover plata | Por qué | kept |
| 2 | make replay: 5 pasos | Qué | kept |
| 3 | AC-1 totales y excepciones iguales, manifiesto ok | AC-1 | kept |
| 4 | Fuera de alcance: rangos en paralelo | Fuera de alcance | kept |

## `E5-S6-conciliador-no-adivina.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Match equivocado mueve plata; decide un humano | Por qué | kept |
| 2 | Dos pasadas | Qué, viñeta 1 | kept |
| 3 | 3 casos → AMBIGUOUS con candidatos y pendiente_humano | Qué, viñeta 2 | kept |
| 4 | Candidatas en EXCEPTION_AMBIGUOUS, no MISSING | Qué, viñeta 3 | kept |
| 5 | Tolerancias sin cambio (3 valores) | Qué, viñeta 4 | kept |
| 6 | AC-1 AMBIGUOUS con verdadera, pendiente_humano, sin match | AC-1 | kept |
| 7 | AC-2 ningún match definitivo equivocado | AC-2 | kept |
| 8 | AC-3 +1 FX, +2 UNEXPLAINED | AC-3 | kept |
| 9 | AC-4 V2 cierra con ambiguas | AC-4 | kept |
| 10 | Fuera de alcance: resolver y aprender | Fuera de alcance | kept |

## `E6-S1-api.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Operar por API como un emisor | Por qué | kept |
| 2 | FastAPI client-credentials; 5 endpoints; OpenAPI publicada | Qué, 3 viñetas | kept |
| 3 | AC-1 200/201; 401 sin token; 401 credenciales; 404; 422 | AC-1 | kept |
| 4 | AC-2 paginación consistente sin repetidos | AC-2 | kept |
| 5 | AC-3 todos los endpoints en OpenAPI | AC-3 | kept |
| 6 | Fuera de alcance: OAuth2 real | Fuera de alcance | kept |

## `E6-S2-webhooks.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Enterarse sin polling | Por qué | kept |
| 2 | 3 eventos a URL configurable | Qué, viñeta 1 | kept |
| 3 | HMAC, backoff exponencial, bitácora | Qué, viñeta 2 | kept |
| 4 | AC-1 firma válida acepta; otra clave 401 | AC-1 | kept |
| 5 | AC-2 2 fallas → 3 intentos crecientes; reenvío sin intentos nuevos | AC-2 | kept |
| 6 | Fuera de alcance: cola persistente | Fuera de alcance | kept |

## `E6-S3-consola.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Buscar, ver conciliación, bloquear con auditoría | Por qué | kept |
| 2 | Búsqueda, vista, bloqueo con motivo y operador, auditoría, ops_event | Qué, 3 viñetas | kept |
| 3 | AC-1 bloqueada al instante; silver la refleja después | AC-1 | clarified |
| 4 | AC-2 sin motivo/operador rechaza; válido audita | AC-2 | kept |
| 5 | AC-3 renderiza sin errores, sin PAN | AC-3 | kept |
| 6 | Fuera de alcance: roles | Fuera de alcance | kept |

## `E7-S1-catalogo.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Catálogo con dueños, dominios, glosario, linaje | Por qué | kept |
| 2 | OpenMetadata 2.1.2 en Gilbert con puertos remapeados | Qué, viñeta 1 | kept |
| 3 | Catálogo propio JSON + HTML | Qué, viñeta 2 | kept |
| 4 | AC-1 make catalog escribe catalog.json e index.html con 5 elementos | AC-1 | kept |
| 5 | AC-2 API responde versión; se saltea sin Gilbert | AC-2 | kept |
| 6 | Fuera de alcance: alta disponibilidad | Fuera de alcance | kept |

## `E7-S2-metadata.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Metadata completa y linaje | Por qué | kept |
| 2 | Dominios, owners, descripciones, glosario, tags | Qué, viñeta 1 | kept |
| 3 | Linaje landing → tableros | Qué, viñeta 2 | kept |
| 4 | Carga por REST | Qué, viñeta 3 | kept |
| 5 | AC-1 gold con owner, descripción, glosario, linaje | AC-1 | kept |
| 6 | AC-2 cinco dominios, términos pedidos, PAN como PII | AC-2 | clarified |
| 7 | AC-3 carga sin errores; gold cumple AC-1; se saltea | AC-3 | kept |
| 8 | Fuera de alcance: linaje por columna en OpenMetadata | Fuera de alcance | kept |

## `E7-S3-impacto.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Qué rompo antes de producción | Por qué | kept |
| 2 | make impact: modelos, dependientes, owners | Qué | kept |
| 3 | AC-1 gasto diario gold, métrica USD, tablero negocio | AC-1 | kept |
| 4 | AC-2 inexistente → error + sugerencias | AC-2 | kept |
| 5 | Fuera de alcance: parseo SQL por columna | Fuera de alcance | kept |

## `E7-S4-mcp.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Operar el catálogo en lenguaje natural | Por qué | kept |
| 2 | Servidor stdio con 3 herramientas; .mcp.json | Qué, viñeta 1 | kept |
| 3 | Brújula lo usa; OpenMetadata /mcp documentado | Qué, viñeta 2 | kept |
| 4 | AC-1 initialize, list y call responden JSON-RPC | AC-1 | kept |
| 5 | Fuera de alcance: HTTP/SSE | Fuera de alcance | kept |

## `E8-S1-ledger.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Registro común de agentes, costo y verificación | Por qué | clarified |
| 2 | SQLite con 9 tablas | Qué | kept |
| 3 | AC-1 tablas y 6 estados; otro valor rechazado | AC-1 | kept |
| 4 | AC-2 tarea con inicio, fin, artefactos | AC-2 | kept |
| 5 | Fuera de alcance: ledger distribuido | Fuera de alcance | kept |

## `E8-S2-estado-vivo.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Regla explícita de estado | Por qué | kept |
| 2 | trabajando: < 60 s con running | Qué, viñeta 1 | kept |
| 3 | ocioso: latido reciente sin tarea | Qué, viñeta 2 | clarified |
| 4 | dormido: sin latido > 5 min con agenda | Qué, viñeta 3 | kept |
| 5 | bloqueado: blocked/pendiente_humano | Qué, viñeta 4 | kept |
| 6 | caído: sin latido y running vieja | Qué, viñeta 5 | clarified |
| 7 | AC-1 cinco estados según la regla | AC-1 | kept |
| 8 | Fuera de alcance: alertas | Fuera de alcance | kept |

## `E8-S3-runtime.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Agentes deciden, herramientas hacen, toda llamada medida | Por qué | kept |
| 2 | Agentes tipados que escriben en el ledger | Qué, viñeta 1 | kept |
| 3 | Gateway: modelo, tokens, costo, latencia | Qué, viñeta 2 | kept |
| 4 | Sin API key → reglas, costo 0 | Qué, viñeta 3 | kept |
| 5 | AC-1 fallback con fila rules costo 0 | AC-1 | kept |
| 6 | AC-2 herramienta falla → failed, events, ocioso | AC-2 | kept |
| 7 | Fuera de alcance: llamadas reales en tests | Fuera de alcance | kept |

## `E8-S4-a2a.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Sin llamadas directas: reemplazar, auditar, escalar | Por qué | kept |
| 2 | Publican y toman del ledger; Agent Card | Qué, viñeta 1 | kept |
| 3 | Mensajes JSON con 4 campos | Qué, viñeta 2 | kept |
| 4 | AC-1 mensaje con 5 campos y destinatario por Agent Card | AC-1 | kept |
| 5 | AC-2 ocho cards con 7 campos | AC-2 | kept |
| 6 | Fuera de alcance: A2A sobre HTTP | Fuera de alcance | kept |

## `E8-S5-subagentes-construccion.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Tablero muestra la construcción | Por qué | kept |
| 2 | 3 subagentes que registran con ledger.py | Qué | kept |
| 3 | AC-1 cada definición indica registrar en ledger.py | AC-1 | clarified |
| 4 | AC-2 log con artifact → tarea construccion con hash | AC-2 | kept |
| 5 | Fuera de alcance: orquestación automática | Fuera de alcance | kept |

## `E8-S6-corrida-diaria.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | El equipo opera un día y el Juez cierra | Por qué | kept |
| 2 | make day/week con 8 agentes en orden | Qué, viñeta 1 | kept |
| 3 | FAIL → re-planifica máx. 2 y escala | Qué, viñeta 2 | kept |
| 4 | AC-1 7+ días: tareas de todos, verificación y resumen por día | AC-1 | kept |
| 5 | AC-2 excepción de plata → pendiente_humano, Balanza no done, agente no aprueba | AC-2 | kept |
| 6 | AC-3 FAIL persistente → 2 re-planes y escala | AC-3 | kept |
| 7 | Fuera de alcance: paralelo | Fuera de alcance | kept |

## `E9-S1-spec-tests.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Trazabilidad verificada sola | Por qué | kept |
| 2 | Parsea, extrae AC, busca tests, corre pytest | Qué | kept |
| 3 | AC-1 AC sin test → FAIL con el AC | AC-1 | kept |
| 4 | AC-2 todos los AC del repo con test | AC-2 | kept |
| 5 | Fuera de alcance: cobertura | Fuera de alcance | kept |

## `E9-S2-dinero.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | ¿Cierra la plata? Toda diferencia explicada | Por qué | kept |
| 2 | Ecuación A con vencido = MISSING abiertas | Qué, viñeta 1 | kept |
| 3 | Ecuación B | Qué, viñeta 2 | clarified |
| 4 | Ecuaciones C y D | Qué, viñeta 3 | kept |
| 5 | AC-1 conciliación correcta → PASS | AC-1 | clarified |
| 6 | AC-2 excepción borrada → FAIL con el lote | AC-2 | kept |
| 7 | Fuera de alcance: doble partida | Fuera de alcance | kept |

## `E9-S3-seguridad.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Cero tolerancia a PAN en el lake | Por qué | kept |
| 2 | Luhn + regex en lake (salvo red), runs, state | Qué | kept |
| 3 | AC-1 PAN o email plantado → FAIL con ubicación | AC-1 | kept |
| 4 | AC-2 pipeline normal → PASS sin falsos positivos | AC-2 | kept |
| 5 | Fuera de alcance: DLP | Fuera de alcance | kept |

## `E9-S4-idempotencia.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Correr dos veces da lo mismo | Por qué | clarified |
| 2 | Re-ejecuta en temporal y compara hashes de 3 capas | Qué | kept |
| 3 | AC-1 todos los hashes coinciden | AC-1 | kept |
| 4 | AC-2 hash independiente del orden | AC-2 | kept |
| 5 | Fuera de alcance: entre versiones de librerías | Fuera de alcance | kept |

## `E9-S5-calidad.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Qué: precisión y recall por tipo, matriz, umbral para 12 tipos, ambiguos sin umbral | Qué, viñetas 1-2 | kept |
| 2 | Qué: matches definitivos equivocados con presentment_links | Qué, viñeta 3 | kept |
| 3 | AC-1 excepción eliminada → recall baja y FAIL | AC-1 | kept |
| 4 | AC-2 match cambiado → match equivocado | AC-2 | kept |
| 5 | AC-3 AMBIGUOUS diaria: falsa alarma solo sin la verdadera | AC-3 | kept |
| 6 | Fuera de alcance: severidad y acción sugerida | Fuera de alcance | kept |

## `E9-S6-afirmaciones.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Dijo que hizo sin evidencia | Por qué | kept |
| 2 | Verifica artefactos de cada done (5 tipos) | Qué | kept |
| 3 | AC-1 done sin artefacto o archivo inexistente → FAIL y lista | AC-1 | kept |
| 4 | AC-2 archivo con hash correcto → PASS | AC-2 | kept |
| 5 | Fuera de alcance: calidad del contenido | Fuera de alcance | kept |

## `E9-S7-gobierno.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Programa fuera de reglas o activo sin dueño = deuda | Por qué | kept |
| 2 | G1 configs válidas contra el mercado | Qué, viñeta 1 | kept |
| 3 | G2 catálogo completo en gold | Qué, viñeta 2 | kept |
| 4 | AC-1 costo sobre el tope → FAIL | AC-1 | kept |
| 5 | AC-2 gold sin owner → FAIL | AC-2 | kept |
| 6 | Fuera de alcance: auditoría legal | Fuera de alcance | kept |

## `E9-S8-reporte.md`

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | El veredicto tiene que poder bloquear un merge o una corrida | Por qué | kept |
| 2 | runs/verify/<ts>.md + .json + latest; make verify ≠ 0 si FAIL | Qué | kept |
| 3 | AC-1 FAIL → código 1 y reportes | AC-1 | kept |
| 4 | AC-2 PASS → código 0 | AC-2 | kept |
| 5 | Fuera de alcance: publicación externa | Fuera de alcance | kept |

## `TEMPLATE.md`

Sin hallazgos en el paso 2: sin cambios.

