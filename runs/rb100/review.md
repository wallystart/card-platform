# RB-100 paso 2 — modo `review` sobre `specs/`

Perfil `docs`, idioma de la prosa: español. Términos: `TERMS.md`. Un hallazgo `meaning` pasa la prueba de los dos lectores (la columna Problem da las dos lecturas); el resto es `style`.
Nota: los hallazgos de `E9-S5` y `E9-S8` aparecieron en el paso 3; la primera pasada del paso 2 los había omitido.

## `E0-S1-esqueleto.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | S4 | style | "Cualquiera ... tiene que poder levantar": sujeto difuso y verbo "levantar" sin definir | "Una persona o un agente instala y prueba el proyecto con un comando." |
| 8 | L4 | style | palabras en inglés fuera de la lista de préstamos: "Ruff", "pytest" sin backticks | Herramientas entre backticks: `ruff`, `pytest` |

0 meaning findings, 2 style findings.

## `E0-S2-manifiesto.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | ES2 | style | "no se puede probar": se impersonal | "nadie puede probar la reproducibilidad ni auditar una ejecución" |
| 1, 4, 7 | W2 | style | "corrida" (TERMS: ejecución) | "ejecución" |
| 16 | L4 | style | "Checkpoint/resume" | "Retomar una ejecución que quedó a medias" |

0 meaning findings, 3 style findings.

## `E0-S3-gilbert.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 10 | W6 | meaning | "se saltea si Gilbert no está en la red": el test también se saltea si corre en el propio Gilbert (E10-S2). Lector A espera exit 0 en Gilbert; lector B espera el salto | Pregunta abierta: la spec no dice qué pasa en Gilbert. No cambia el test |
| 4 | S2 | style | Descripción de 2 ideas con dos puntos | Dos oraciones |
| 16 | L4 | style | "Hardening" | "Endurecimiento del servidor" |

1 meaning findings, 2 style findings.

## `E1-S1-playbook-mercado.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W2 | style | "cepo" sin definir; TERMS usa régimen de FX controlado | "control cambiario (cepo)" |
| 8 | W6 | style | "(+ CL y PE sin emisión local)": el signo + no dice si son mercados validados por AC-2 | "También CL y PE, sin emisión local" |
| 7 | L4 | style | "YAML", "pydantic" fuera de backticks | `pydantic`; YAML es nombre de formato |

0 meaning findings, 3 style findings.

## `E1-S2-playbook-cliente.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W2 | style | "hay que poder leerla y validarla": ES2 y sujeto implícito | "La plataforma lee y valida el playbook de cliente igual que un playbook de mercado." |
| 7 | L4 | style | "pricing" | "precios (`pricing`)" |
| 12 | ES2 | style | "no se aceptan campos sin esquema" | "el validador rechaza los campos que no están en el esquema" |

0 meaning findings, 3 style findings.

## `E1-S3-resolvedor.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 20 | W1 | meaning | "Aprobación humana de bloqueos": lector A entiende bloqueos de tarjeta; lector B, conflictos `block` de programa | "Aprobación humana de los conflictos `block`" |
| 8 | W2 | style | "requiere humano" (TERMS: espera la decisión de una persona); "bloqueos" sin calificar | "conflicto `block`"; "espera la decisión de una persona" |
| 7 | S2 | style | Oración de 2 ideas con flechas y paréntesis | Dos oraciones |

1 meaning findings, 2 style findings.

## `E1-S4-escenarios.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 12 | W4 | meaning | "los escenarios con cambios reales": lector A incluye `inflation_spike`; lector B no. El test exige diferencias en los cuatro | "los cuatro escenarios (`ar_cepo_on`, `ar_cepo_off`, `ar_devaluation_shock`, `inflation_spike`) tienen al menos una diferencia" |
| 4 | W2 | style | "cepo" | "control cambiario (cepo)" |
| 14 | ES2 | style | "se escribe un diff" | "el resolvedor escribe un diff" |

1 meaning findings, 2 style findings.

## `E10-S1-corrida-programada.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 7 | W6 | meaning | "`make gilbert-deploy` ... instala un cron": desde E10-S2 lo instala `make gilbert-cron-on`. Lector A corre deploy y espera el cron; lector B no | "`make gilbert-deploy` copia el código; `make gilbert-cron-on` instala el cron" |
| 14 | W6 | meaning | AC-2 "está la corrida programada": con el cron comentado (E10-S2) el test sigue pasando porque busca el texto de la línea. Lector A entiende activa; lector B, presente | Pregunta abierta: ¿AC-2 pide la línea activa o presente? |
| 1, 7 | W2 | style | "corrida" | "ejecución" |

2 meaning findings, 1 style findings.

## `E10-S2-airflow.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 5 | W2 | style | "fecha de negocio" (TERMS: día de negocio); "agente dueño" correcto | "día de negocio" |

0 meaning findings, 1 style findings.

## `E10-S3-manifiesto-dominio.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 7 | W2 | style | "owner" | "dueño" |
| 11 | W6 | style | AC-1 dice "y DAG"; desde E10-S2 es una tarea del DAG de la plataforma | "y su tarea en el DAG de la plataforma" |

0 meaning findings, 2 style findings.

## `E11-S1-tablero-agentes.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 7 | W4 | meaning | "completadas hoy/semana": lector A cuenta la semana calendario; lector B, los últimos 7 días. El código usa los últimos 7 días | "completadas hoy y en los últimos 7 días" |

1 meaning findings, 0 style findings.

## `E11-S2-roi.md`

Sin hallazgos.

0 meaning findings, 0 style findings.

## `E11-S3-tablero-negocio.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W2 | style | "Negocio quiere" | "El equipo de negocio quiere" |

0 meaning findings, 1 style findings.

## `E2-S1-entidades.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 7 | S2 | style | Descripción de 32 palabras | Dos oraciones |
| 17 | W4 | style | "durante la ventana": la ventana no está nombrada, pero solo está en Fuera de alcance | "durante el horizonte generado" |

0 meaning findings, 2 style findings.

## `E2-S2-autorizaciones.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 14 | W6 | meaning | "las franjas 12-14 h y 20-22 h ... que 7-9 h": lector A incluye la hora 14; lector B no. El test usa las horas 12 y 13, 20 y 21, 7 y 8 | "12:00 a 13:59 y 20:00 a 21:59 tienen más eventos que 07:00 a 08:59" |
| 4 | W4 | style | "todo lo demás" | "la presentación y la liquidación" |
| 8 | L4 | style | "almuerzo/cena" con barra | "almuerzo y cena" |

1 meaning findings, 2 style findings.

## `E2-S3-archivos-red.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 7 | W4 | meaning | "algunas tardías": lector A espera unas pocas por día; lector B, una tasa. El generador usa 0.5% de las autorizaciones presentables, a 5-8 días | "tardías: tasa `late_presentment` (0.5% por defecto), a 5-8 días" |
| 8 | W2 | style | "fees de intercambio" (TERMS: comisión de intercambio) | "comisión de intercambio" |
| 4 | W2 | style | "pata" | "fuente" |

1 meaning findings, 2 style findings.

## `E2-S4-usdc.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 8 | W4 | meaning | "Algunas confirmaciones llegan 1-2 días tarde": lector A espera unas pocas; lector B, una proporción. El generador demora 15% de las transferencias | "15% de las confirmaciones llegan 1 o 2 días tarde" |
| 4 | L4 | style | "on-chain", "Global Card" | "en cadena (on-chain)"; Global Card es nombre de producto |
| 7 | L4 | style | "Ledger mock" | "Ledger simulado" |

1 meaning findings, 2 style findings.

## `E2-S5-credito-cobranza.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 7 | S2 | style | Descripción de 31 palabras | Lista con viñetas |

0 meaning findings, 1 style findings.

## `E2-S6-ops-consola.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | ES2 | style | "tienen que llegar al lake" | "El pipeline los ingiere al lake" |

0 meaning findings, 1 style findings.

## `E2-S7-anomalias.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 7 | W6 | meaning | "mínimo garantizado por tipo": lector A pone 1; lector B, otro número. El generador garantiza 2 (`MIN_PER_TYPE`) | "mínimo 2 por tipo" |
| 4 | ES2 | style | "no se puede medir" | "el Juez no puede medir" |

1 meaning findings, 1 style findings.

## `E2-S8-anomalias-ambiguas.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 8-13 | S2 | style | Un viñeta de 70 palabras | Una viñeta por tipo |
| 19 | W4 | style | "cuando miro la landing" | "cuando leo `lake/landing/`" |

0 meaning findings, 2 style findings.

## `E3-S1-contratos.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W2 | style | "dueño" y "owner" en el mismo texto | "dueño" en la prosa, `owner` en el campo |
| 8 | L4 | style | "registry" en el texto | "registro (`contracts/registry.yaml`)" |

0 meaning findings, 2 style findings.

## `E3-S2-token-vault.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | L4 | style | "lakehouse" (préstamo aceptado), "PCI" sin expandir | W5: "PCI DSS (estándar de seguridad de datos de tarjetas)" |
| 7-8 | W1 | style | "token" sin calificar | "token de tarjeta" |

0 meaning findings, 2 style findings.

## `E3-S3-ingesta-bronze.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 8 | W1 | meaning | "alerta para Lupa": lector A crea una excepción; lector B, un evento del ledger. El código escribe un evento | "alerta (evento del ledger) para Lupa" |
| 7 | S2 | style | Lista de 5 columnas en una oración larga | Dos oraciones |
| 9 | L4 | style | "dedupe" | "deduplicación" |

1 meaning findings, 2 style findings.

## `E3-S4-iceberg.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | S2 | style | Descripción de 33 palabras | Dos oraciones |

0 meaning findings, 1 style findings.

## `E4-S1-silver.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 7 | L4 | style | "auth" en la prosa | "autorizaciones" |
| 7-9 | S2 | style | Viñeta de 45 palabras | Lista de modelos |

0 meaning findings, 2 style findings.

## `E4-S2-fx-inflacion.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W2 | style | "hay que ver": ES2 | "El tablero muestra" |

0 meaning findings, 1 style findings.

## `E4-S3-gold.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W2 | style | "Negocio necesita" | "El equipo de negocio necesita" |
| 13 | W2 | style | "owner" (TERMS: dueño) | "dueño" |

0 meaning findings, 2 style findings.

## `E4-S4-metricas-confianza.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 8 | W2 | style | "owner" | "dueño" |

0 meaning findings, 1 style findings.

## `E5-S1-estados.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W2 | style | "Cada transacción tiene que poder explicar" | "Cada transacción guarda su estado y su historial" |

0 meaning findings, 1 style findings.

## `E5-S2-match-auth-presentacion.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 13 | W1 | meaning | "se concilian por heurística": lector A espera estado `SETTLED`; lector B, un emparejamiento. El test verifica emparejamientos por heurística y que ninguna sea huérfana | "tienen un emparejamiento por heurística" |
| 19 | T3 | meaning | Fuera de alcance "Presentaciones parciales múltiples" y E5-S6 las cubre: lector A cree que no hay soporte; lector B lee E5-S6 | "Resolver presentaciones parciales múltiples (E5-S6 las marca `AMBIGUOUS`)" |
| 1, 9 | W2 | style | "Matching", "match" (TERMS: emparejamiento) | "Emparejamiento" |

2 meaning findings, 1 style findings.

## `E5-S3-match-liquidacion.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W4 | style | "lo que corresponde" | "el neto calculado" |
| 1 | W2 | style | "Matching" | "Emparejamiento" |

0 meaning findings, 2 style findings.

## `E5-S4-excepciones.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 11 | W2 | style | "el verificador" (TERMS: Juez); "0,98" con coma decimal | "el Juez"; "0.98" y "0.95" |
| 8 | W1 | style | "acción monetaria" y "excepción monetaria": la primera es un ajuste, no una excepción | "ningún ajuste de plata automático" |

0 meaning findings, 2 style findings.

## `E5-S5-backfill.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W4 | style | "(archivo corregido, bug)": ejemplos sin "por ejemplo" | "por ejemplo: un archivo corregido o un error" |

0 meaning findings, 1 style findings.

## `E5-S6-conciliador-no-adivina.md`

Sin hallazgos.

0 meaning findings, 0 style findings.

## `E6-S1-api.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 7 | W1 | style | "token" sin calificar | "token de acceso" |
| 12 | S2 | style | AC-1 con 5 casos en una oración de 33 palabras | Lista de casos |

0 meaning findings, 2 style findings.

## `E6-S2-webhooks.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | L4 | style | "polling", "backoff" | "consultar periódicamente"; "espera exponencial (backoff)" |
| 10 | ES2 | style | "cuando se envía" | "cuando la plataforma lo envía" |

0 meaning findings, 2 style findings.

## `E6-S3-consola.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 13 | W4 | style | "al instante": el test consulta la API justo después del bloqueo | "en la consulta siguiente" |
| 14 | ES2 | style | "se rechaza" | "la consola lo rechaza" |

0 meaning findings, 2 style findings.

## `E7-S1-catalogo.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W2 | style | "owners" | "dueños" |

0 meaning findings, 1 style findings.

## `E7-S2-metadata.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 13 | W4 | meaning | "los términos pedidos": lector A busca los del backlog; lector B, los del glosario completo. El test exige seis: cliente activo, presentación, liquidación, conciliado, monto en riesgo, CFT/APR | Listar los seis términos y los cinco dominios |
| 11 | W1 | style | "activos gold": "activo" solo (TERMS: activo del catálogo) | "activos del catálogo en gold" |

1 meaning findings, 1 style findings.

## `E7-S3-impacto.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 8 | W2 | style | "owners a avisar" | "dueños a avisar" |

0 meaning findings, 1 style findings.

## `E7-S4-mcp.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W5 | style | "MCP" sin expandir | "Model Context Protocol (MCP)" |

0 meaning findings, 1 style findings.

## `E8-S1-ledger.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | ES2 | style | "no se puede saber" | "nadie puede saber" |

0 meaning findings, 1 style findings.

## `E8-S2-estado-vivo.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 7 | W4 | meaning | "latido reciente": lector A usa menos de 60 s; lector B, menos de 5 min. El código usa menos de 300 s (`SLEEP_S`) | "latido de menos de 5 min" |
| 8 | W4 | meaning | "tarea `running` vieja": lector A pone 5 min; lector B, 60 s. El código usa latido de 60 s o más (`WORKING_S`) | "tarea `running` con el último latido de 60 s o más" |

2 meaning findings, 0 style findings.

## `E8-S3-runtime.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 7 | W1 | style | "tokens" sin calificar | "tokens del modelo" |

0 meaning findings, 1 style findings.

## `E8-S4-a2a.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 1, 4 | W5 | style | "A2A" sin expandir | "agente a agente (A2A)" |

0 meaning findings, 1 style findings.

## `E8-S5-subagentes-construccion.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 11 | W4 | style | "indica registrar" | "pide registrar su trabajo con" |

0 meaning findings, 1 style findings.

## `E8-S6-corrida-diaria.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 13 | W2 | style | "excepción de plata" (TERMS: excepción monetaria) | "excepción monetaria" |
| 1 | W2 | style | "Corrida" | "Ejecución" |

0 meaning findings, 2 style findings.

## `E9-S1-spec-tests.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W1 | style | "se chequea sola" | "el Juez la verifica en cada ejecución" |

0 meaning findings, 1 style findings.

## `E9-S2-dinero.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 13 | W2 | style | "excepción de plata" | "excepción monetaria" |
| 7-9 | W5 | style | "MISSING" abreviado | `MISSING_PRESENTMENT` |

0 meaning findings, 2 style findings.

## `E9-S3-seguridad.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W5 | style | "PCI", "DLP" sin expandir | "PCI DSS"; "prevención de fuga de datos (DLP)" |

0 meaning findings, 1 style findings.

## `E9-S4-idempotencia.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | S4 | style | "Si correr dos veces da distinto" | "Si dos ejecuciones con la misma semilla dan resultados distintos" |

0 meaning findings, 1 style findings.

## `E9-S5-calidad.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 13 | W2 | style | "match" (TERMS: emparejamiento). Agregado al reescribir: faltaba en la primera pasada | "emparejamiento" |

0 meaning findings, 1 style findings.

## `E9-S6-afirmaciones.md`

Sin hallazgos.

0 meaning findings, 0 style findings.

## `E9-S7-gobierno.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 7 | W2 | style | "configs de programa" (TERMS: programa); "activo gold" | "programas"; "activo del catálogo en gold" |
| 10 | W2 | style | "activo gold sin owner" | "activo del catálogo en gold sin dueño" |

0 meaning findings, 2 style findings.

## `E9-S8-reporte.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 4 | W2 | style | "corrida" (TERMS: ejecución). Agregado al reescribir: faltaba en la primera pasada | "ejecución" |

0 meaning findings, 1 style findings.

## `TEMPLATE.md`

Sin hallazgos.

0 meaning findings, 0 style findings.

## Total

57 specs revisadas. 16 meaning findings, 80 style findings.

| Rule | meaning | style |
|---|---|---|
| ES2 | 0 | 8 |
| L4 | 0 | 13 |
| S2 | 0 | 9 |
| S4 | 0 | 2 |
| T3 | 1 | 0 |
| W1 | 3 | 6 |
| W2 | 0 | 29 |
| W4 | 7 | 7 |
| W5 | 0 | 4 |
| W6 | 5 | 2 |
