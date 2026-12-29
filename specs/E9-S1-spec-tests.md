# E9-S1 V1 Spec ↔ tests

## Por qué
"El cuello de botella es revisar": la trazabilidad spec → test se chequea sola.

## Qué
- Parsea `specs/*.md`, extrae `AC-n`, busca `test_<id>_ac<n>`, corre pytest.

## Criterios
- **AC-1** Dada una spec con un AC sin test, cuando corre V1, entonces da FAIL y lista el AC.
- **AC-2** Dadas las specs del repo, cuando corre V1 estático, entonces todos los AC tienen test.

## Fuera de alcance
- Cobertura de código.
