# E9-S7 Gobierno

## Por qué
Un programa fuera de su playbook de mercado o un activo del catálogo sin dueño son deuda regulatoria.

## Qué
- G1: cada programa es válido contra su playbook de mercado.
- G2: catálogo completo para todo activo del catálogo en gold.
- G3: cuenta las specs que usan una palabra de la columna Not de `TERMS.md`. Es informativo: nunca da FAIL.

## Criterios
- **AC-1** Dado un programa con costo por encima del tope del mercado, cuando corre G1, entonces FAIL.
- **AC-2** Dado un activo del catálogo en gold sin dueño, cuando corre G2, entonces FAIL.
- **AC-3** Dada una spec que usa una palabra de la columna Not de `TERMS.md` fuera del código, cuando corre G3, entonces
  la cuenta y da PASS; una palabra calificada o dentro de backticks no cuenta.

## Fuera de alcance
- Auditoría legal real.
