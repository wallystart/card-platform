# E0-S1 Esqueleto y entrada única

## Por qué
Una persona que revisa el repo o un agente instala y prueba el proyecto con un solo comando.

## Qué
- `uv` y `pyproject.toml`. El `Makefile` tiene los objetivos `setup test lint run verify demo clean`.
- `ruff` y `pytest`. El `.gitignore` excluye `lake/ state/ runs/*.parquet`.

## Criterios
- **AC-1** Dado un clon limpio, cuando corro `make setup && make test`, entonces termina con código 0.
- **AC-2** Dado el Makefile, cuando lo leo, entonces tiene los objetivos `setup test lint run verify demo clean`.

## Fuera de alcance
- Integración continua remota (CI).
