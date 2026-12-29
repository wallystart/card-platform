# E9-S1 V1 Spec ↔ tests

## Por qué
"El cuello de botella es revisar": el Juez verifica la trazabilidad spec → test en cada ejecución.

## Qué
- V1 parsea `specs/*.md`, extrae cada `AC-n`, busca `test_<id>_ac<n>` y corre pytest.

## Criterios
- **AC-1** Dada una spec con un AC sin test, cuando corre V1, entonces da FAIL y lista el AC.
- **AC-2** Dadas las specs del repo, cuando corre V1 estático, entonces todos los AC tienen test.

## Fuera de alcance
- Cobertura de código.
