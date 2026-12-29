# E1-S1 Esquema de playbook de mercado

## Por qué
Entrar a un mercado (inflación, cepo, cuotas, métrica de costo) tiene que ser configuración validada, no código.

## Qué
- YAML por mercado validado con pydantic (`src/cardplat/playbooks/models.py`). Valores sintéticos, comentados.
- Mercados: AR, MX, CO, BR, GLOBAL (+ CL y PE sin emisión local).

## Criterios
- **AC-1** Dado un YAML con un campo inválido o faltante, cuando lo cargo, entonces falla con un mensaje que nombra
  el archivo y el campo.
- **AC-2** Dados los playbooks del repo, cuando los cargo, entonces AR, MX, CO, BR y GLOBAL validan y cada archivo
  dice que es sintético.

## Fuera de alcance
- Regulación real de cada país.
