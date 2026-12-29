# RB-100 paso 4 — modo `rewrite` con perfil `prompts`

Archivos: `CLAUDE.md`, `.claude/agents/forja-builder.md`, `.claude/agents/juez-verifier.md`, `.claude/agents/lupa-tester.md`.

## `CLAUDE.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 1 | L1 | meaning | El prompt no dice el idioma de la prosa ni el de la respuesta: un agente puede responder en inglés | `Idioma: es. Idioma de respuesta: es. Código: en.` |
| 54 | W4 | meaning | "Commits chicos y frecuentes": lector A hace un commit por historia; lector B, uno por paso | Se mantiene la frase; queda como pregunta abierta |
| 55 | W6 | meaning | "más de ~3 intentos": lector A para en el tercero; lector B, en el cuarto o quinto | "después de 3 intentos" y pregunta abierta: ¿3 exactos? |
| 32 | W4 | meaning | "si una spec pasa de una pantalla": lector A usa 40 líneas; lector B, 80 | Pregunta abierta: [VALUE NEEDED: líneas máximas] |
| 1-90 | T4 | meaning | No hay ejemplo de la salida final (`docs/ESTADO.md`) | Pregunta abierta: [VALUE NEEDED: ejemplo]. No se inventa |
| 7-12 | K1 | style | Reglas con "tiene que", "nunca" y "no" en minúscula | DEBE / NO DEBE |
| 14-20 | T1 | style | Pasos de cada historia en una línea con flechas | Lista numerada |
| 1-90 | T5 | style | Orden: qué es, cómo trabajar, stack, Gilbert, reglas duras | Objetivo, reglas duras, cómo trabajar, detalles |
| 31, 45, 60 | W2 | style | "verificador", "corrida" (TERMS: Juez, ejecución) | "Juez", "ejecución" |

5 meaning findings, 4 style findings.

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Leer CLAUDE.md entero antes de tocar nada; después BACKLOG.md y docs/CONTEXTO.md | Cita inicial | kept |
| 2 | Proyecto end-to-end, emisor/procesador tipo Pomelo, equipo de agentes y verificador | Objetivo | kept |
| 3 | Real, ejecutado y medible; mostrarse corriendo; explicarse en 2 minutos | Objetivo | kept |
| 4 | Julian no mira; no preguntar; lectura razonable; DECISIONES con fecha y por qué; seguir | Cómo trabajar, viñeta 1 | kept |
| 5 | Épica por épica en orden; 6 pasos por historia | Cómo trabajar, viñeta 2 | kept |
| 6 | Commits chicos y frecuentes con el ID de la historia | Cómo trabajar, viñeta 3 | open question |
| 7 | Trabado > ~3 intentos → BLOQUEOS y siguiente historia independiente | Cómo trabajar, viñeta 4 | open question |
| 8 | Fin de épica: make verify y reporte en runs/verify/ | Cómo trabajar, viñeta 5 | kept |
| 9 | Antes de cortar: ESTADO.md con hecho, no hecho, cómo levantar, demo | Cómo trabajar, viñeta 6 | kept |
| 10 | Formato de spec con 4 secciones y plantilla | Specs | kept |
| 11 | Cada AC-n con al menos un test test_<id>_acN; el verificador chequea | Specs, viñeta 1 | kept |
| 12 | Nada de documentos largos; más de una pantalla → partir | Specs, viñeta 2 | open question |
| 13 | Stack (6 viñetas) | Stack | kept |
| 14 | Opción más simple; fallback del backlog | Stack | kept |
| 15 | ssh gilbert; contraseña fuera del repo, archivos y logs; la pasa Julian | Gilbert, viñetas 1-2 | kept |
| 16 | E0-S3 acceso por clave; después no usar la contraseña | Gilbert, viñeta 3 | kept |
| 17 | Medir recursos antes de instalar y anotar en GILBERT.md | Gilbert, viñeta 4 | kept |
| 18 | Usos de Gilbert (3) | Gilbert, viñeta 5 | kept |
| 19 | No borrar nada en Gilbert; todo bajo ~/card-platform/ y compose propio; puerto ocupado → otro y anotar | Gilbert, viñetas 6-7 | kept |
| 20 | Reglas duras 1 a 7 | Reglas duras | kept |
| 21 | Definición de terminado: make demo, make test, make verify, ESTADO | Cuándo está terminado | kept |

## `.claude/agents/forja-builder.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 5 | L1 | meaning | Sin idioma de respuesta | Línea de idioma |
| 5-14 | K3 | meaning | No dice qué devolver al terminar | "Salida: la spec, los tests, el código, la evidencia y una tarea `done` en el ledger" (lo que ya piden los pasos) |
| 13-14 | T5 | style | Reglas duras después de los pasos | Reglas antes de los pasos |
| 9 | T1 | style | Paso 3 con dos acciones | Pasos 3 y 4 |

2 meaning findings, 2 style findings.

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Leer CLAUDE.md, la historia y TEMPLATE | Paso 1 | kept |
| 2 | Escribir la spec con 4 secciones | Paso 2 | kept |
| 3 | Tests que fallen; código mínimo hasta make test verde | Pasos 3-4 | kept |
| 4 | Ejecutar de verdad y guardar evidencia en runs/evidence/ | Paso 5 | kept |
| 5 | Registrar en el ledger con el comando dado | Paso 6 | kept |
| 6 | Reglas duras (4) y no mergear | Reglas duras | kept |

## `.claude/agents/juez-verifier.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 5 | L1 | meaning | Sin idioma de respuesta | Línea de idioma |
| 5-10 | K3 | meaning | No dice qué devolver | "Salida: veredicto, evidencia de cada FAIL y tarea en el ledger" |
| 2 | W2 | style | "Verificador" (TERMS: Juez) | "Juez" |

2 meaning findings, 1 style finding.

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Solo lectura: no editar código ni datos | Reglas | kept |
| 2 | make verify, o --quick si piden rápido | Paso 1 | kept |
| 3 | Leer latest.md y citar evidencia exacta de cada FAIL | Paso 2 | kept |
| 4 | Registrar con --status done, o failed si FAIL | Paso 3 | kept |
| 5 | Nunca PASS sin reporte; nunca arreglar para que pase | Reglas | kept |

## `.claude/agents/lupa-tester.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 5 | L1 | meaning | Sin idioma de respuesta | Línea de idioma |
| 5-8 | T1 | style | Cuatro acciones en una oración | Pasos numerados |

1 meaning finding, 1 style finding.

| # | Requirement in the original | Where in the new text | Status |
|---|---|---|---|
| 1 | Leer la spec; buscar test_<id>_ac<n> | Pasos 1-2 | kept |
| 2 | Agregar tests faltantes y casos borde (4 ejemplos) | Paso 3 | kept |
| 3 | Correr make test | Paso 4 | kept |
| 4 | Bug: no arreglarlo; test rojo; registrar blocked con nota | Regla y paso 5 | kept |
| 5 | Todo pasa: done con los tests como artefactos | Paso 6 | kept |
