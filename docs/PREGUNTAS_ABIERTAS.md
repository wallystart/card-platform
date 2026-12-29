# Preguntas abiertas

Cada `[VALUE NEEDED]` y cada pregunta abierta que dejó RB-100 (2026-12-29). Nadie inventó un valor: cada una espera
una respuesta de una persona.

| # | Dónde | Pregunta | Por qué importa |
|---|---|---|---|
| 1 | `CLAUDE.md`, "Cómo trabajar" | "Commits chicos y frecuentes": [VALUE NEEDED: tamaño máximo o frecuencia de un commit] | Un agente hace un commit por historia; otro, uno por paso |
| 2 | `CLAUDE.md`, "Cómo trabajar" | El original dice "más de ~3 intentos". [VALUE NEEDED: ¿3 exactos?] | Decide cuándo un agente deja una historia en `docs/BLOQUEOS.md` |
| 3 | `CLAUDE.md`, "Specs" | "Si una spec pasa de una pantalla": [VALUE NEEDED: cantidad máxima de líneas de una spec] | Decide cuándo partir una spec |
| 4 | `CLAUDE.md`, "Cuándo está terminado" | Regla T4 del perfil `prompts`: [VALUE NEEDED: ejemplo de salida de `docs/ESTADO.md` al cortar] | Sin ejemplo, cada agente arma `docs/ESTADO.md` a su manera |
| 5 | `CLAUDE.md` | ¿Hay que leer `TERMS.md` antes de escribir prosa? El original no lo pide | Sin esa instrucción, los agentes pueden volver a usar las palabras de la columna Not |
| 6 | `specs/E0-S3-gilbert.md`, AC-1 | Desde E10-S2 el test de AC-1 también se saltea si corre en el propio Gilbert. ¿AC-1 lo dice? | El AC promete "sale con 0" y el test no lo prueba en Gilbert |
| 7 | `specs/E10-S1-corrida-programada.md`, AC-2 | Con el cron comentado (E10-S2), el test de AC-2 pasa porque busca el texto de la línea. ¿AC-2 pide la línea activa o solo presente? | Hoy el test pasa aunque no haya ejecución programada por cron |
| 8 | `TERMS.md` | La skill pide confirmar cada término antes de cambiar archivos; el trabajo fue desatendido. ¿Confirmás las elecciones (por ejemplo, "ejecución" en vez de "corrida", "Juez" en vez de "verificador")? | Las elecciones están en `docs/DECISIONES.md` y en `runs/rb100/terms.md` |
