Pegá esto como primer mensaje en Claude Code, parado en la carpeta del proyecto:

---

Leé `CLAUDE.md`, `docs/CONTEXTO.md` y `BACKLOG.md` en ese orden. Vas a implementar el backlog end-to-end, en modo
desatendido: no me preguntes nada que frene el trabajo; anotá cada decisión en `docs/DECISIONES.md` y seguí.

- Arrancá por E0. Para E0-S3, la contraseña de `ssh gilbert` es: <PEGALA ACÁ>. Usala solo para `ssh-copy-id`;
  no la escribas en ningún archivo, commit ni log.
- Seguí el orden del backlog (o el "orden sugerido si el tiempo es corto" si ves que no llegás).
- Cada historia: spec mínima → tests → código → ejecución real con evidencia en `runs/` → tilde en el backlog.
- Al terminar cada épica corré `make verify` y guardá el reporte.
- Antes de cortar, dejá `docs/ESTADO.md` con cómo levantar la demo.
