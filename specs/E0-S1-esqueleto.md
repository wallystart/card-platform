# E0-S1 Esqueleto y entrada única

## Por qué
Cualquiera (una persona que revisa el repo o un agente) tiene que poder levantar el proyecto con un solo comando.

## Qué
- `uv` + `pyproject.toml`, `Makefile` con `setup test lint run verify demo clean`.
- Ruff + pytest. `.gitignore` para `lake/ state/ runs/*.parquet`.

## Criterios
- **AC-1** Dado un clon limpio, cuando corro `make setup && make test`, entonces termina con código 0.
- **AC-2** Dado el Makefile, cuando lo leo, entonces tiene los objetivos `setup test lint run verify demo clean`.

## Fuera de alcance
- CI remoto.
