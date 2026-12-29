# RB-100 paso 5 — `docs/ESTADO.md` y `docs/DEMO.md`, perfil `docs`

## `docs/ESTADO.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 14-17 | S2 | style | 12 objetivos de make en una oración con separadores · | Tabla de objetivos |
| 42-44 | W6 | style | Números con punto de miles y coma decimal: "8.352", "0,545", "50k" | `8352`, `0.545`, `50000` |
| 4, 63, 68 | W2 | style | "verificador", "corrida", "matching", "matches" (TERMS: Juez, ejecución, emparejamiento) | Términos de `TERMS.md` |
| 77 | W2 | style | "Toda diferencia de plata" (TERMS: excepción monetaria) | "Toda excepción monetaria" |
| 92 | ES2 | style | "no se puede atribuir; se modeló" | "nadie puede atribuir"; "el generador la modela" |
| 82 | W7 | style | "lo vio V2" con dos sustantivos posibles | Sujeto explícito |

0 meaning findings, 6 style findings.

## `docs/DEMO.md`

| Line | Rule | Impact | Problem | Fix |
|---|---|---|---|---|
| 3-5 | S2 | style | Lista de 4 servicios en una oración de 36 palabras | Lista |
| 18, 47 | W6 | style | "≈2,6 días", "50k" | "≈2.6 días", "50000" |
| 25 | W2 | style | "Excepción de plata" (TERMS: excepción monetaria) | "Excepción monetaria" |
| 33 | W1 | style | "Bloqueo desde la consola" sin calificar | "Bloqueo de tarjeta desde la consola" |
| 35 | W4 | style | "al instante" | "en la consulta siguiente" |
| 42 | W1 | style | "16 activos" ("activo" sin calificar) | "16 activos del catálogo" |
| 7-60 | ES1 | style | Mezcla de infinitivo ("Mostrar", "Decir") e imperativo | Imperativo con vos en todo el texto |

0 meaning findings, 7 style findings.

## Preservación

Cada hecho, número, comando, ruta y captura de los dos archivos está en el texto nuevo. Cambió la forma de los números
(`8352` por "8.352"), no el valor. Ningún requisito cambió: los dos archivos describen el estado; no tienen tests.
