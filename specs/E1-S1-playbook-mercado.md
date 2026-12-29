# E1-S1 Esquema de playbook de mercado

## Por qué
Entrar a un mercado (inflación, control cambiario, cuotas, métrica de costo) es configuración validada, no código.

## Qué
- Un YAML por mercado, validado con `pydantic` (`src/cardplat/playbooks/models.py`). Los valores son sintéticos y cada
  archivo lo dice en un comentario.
- Mercados: AR, MX, CO, BR y GLOBAL. También CL y PE, sin emisión local.

## Criterios
- **AC-1** Dado un YAML con un campo inválido o faltante, cuando lo cargo, entonces falla con un mensaje que nombra
  el archivo y el campo.
- **AC-2** Dados los playbooks de mercado del repo, cuando los cargo, entonces AR, MX, CO, BR y GLOBAL validan y cada
  archivo dice que es sintético.

## Fuera de alcance
- Regulación real de cada país.
