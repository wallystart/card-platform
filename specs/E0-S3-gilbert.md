# E0-S3 Acceso a Gilbert por clave

## Por qué
Gilbert hace de entorno productivo: servicios pesados y ejecuciones programadas. Gilbert necesita acceso sin contraseña.

## Qué
- Acceso por clave SSH.
- Relevamiento de recursos y puertos en `docs/GILBERT.md`.
- Carpeta `~/card-platform/`.

## Criterios
- **AC-1** Dada la máquina local, cuando corro `ssh -o BatchMode=yes gilbert true`, entonces sale con 0. El test se
  saltea si Gilbert no está en la red.
- **AC-2** Dado `docs/GILBERT.md`, cuando lo leo, entonces tiene CPU, RAM, disco, puertos y la decisión de servicios.

## Fuera de alcance
- Endurecimiento del servidor (hardening).

## Preguntas abiertas
- Desde E10-S2 el test de AC-1 también se saltea si corre en el propio Gilbert. ¿AC-1 lo dice? Ver
  `docs/PREGUNTAS_ABIERTAS.md`.
