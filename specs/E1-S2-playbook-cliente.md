# E1-S2 Esquema de playbook de cliente

## Por qué
Un cliente global (QuickBite) trae su forma de dar crédito. La plataforma lee y valida el playbook de cliente igual que
un playbook de mercado.

## Qué
- YAML de cliente con: producto, moneda y modelo de precios (`pricing`), política de crédito, cuotas, ciclo, cobranza,
  países y nivel de KYC.

## Criterios
- **AC-1** Dado `playbooks/clients/QuickBite.yaml`, cuando lo cargo, entonces valida y tiene países objetivo.
- **AC-2** Dado un playbook de cliente con un campo desconocido, cuando lo cargo, entonces falla: el validador rechaza
  los campos que no están en el esquema.

## Fuera de alcance
- Más de un producto por cliente.
