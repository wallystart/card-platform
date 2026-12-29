# E9-S6 V6 Afirmaciones de agentes

## Por qué
"Dijo que hizo y no hay evidencia" es el modo de falla típico de un agente.

## Qué
- Para cada tarea `done` del ledger, verifica sus artefactos (archivo + hash, filas, commit, test, excepción).

## Criterios
- **AC-1** Dada una tarea `done` sin artefactos o con un archivo inexistente, cuando corre V6, entonces FAIL y la lista.
- **AC-2** Dada una tarea `done` con un archivo existente y su hash correcto, cuando corre V6, entonces PASS.

## Fuera de alcance
- Juzgar la calidad del contenido del artefacto.
