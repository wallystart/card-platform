# E0-S3 Acceso a Gilbert por clave

## Por qué
Gilbert hace de "entorno productivo": servicios pesados y corridas programadas. Necesita acceso sin contraseña.

## Qué
- Acceso por clave SSH; relevamiento de recursos y puertos en `docs/GILBERT.md`; carpeta `~/card-platform/`.

## Criterios
- **AC-1** Dada la máquina local, cuando corro `ssh -o BatchMode=yes gilbert true`, entonces sale con 0 (se saltea si
  Gilbert no está en la red).
- **AC-2** Dado `docs/GILBERT.md`, cuando lo leo, entonces tiene CPU, RAM, disco, puertos y la decisión de servicios.

## Fuera de alcance
- Hardening del servidor.
