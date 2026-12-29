# E1-S2 Esquema de playbook de cliente global

## Por qué
Un cliente global (QuickBite) trae su forma de dar crédito; hay que poder leerla y validarla igual que un mercado.

## Qué
- YAML de cliente con producto, moneda y modelo de pricing, política de crédito, cuotas, ciclo, cobranza, países, KYC.

## Criterios
- **AC-1** Dado `playbooks/clients/QuickBite.yaml`, cuando lo cargo, entonces valida y tiene países objetivo.
- **AC-2** Dado un playbook de cliente con un campo desconocido, cuando lo cargo, entonces falla (no se aceptan
  campos sin esquema).

## Fuera de alcance
- Más de un producto por cliente.
