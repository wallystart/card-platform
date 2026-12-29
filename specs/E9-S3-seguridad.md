# E9-S3 V3 Seguridad del dato

## Por qué
Un solo PAN en el lake rompe el argumento de PCI DSS: cero tolerancia.

## Qué
- Escaneo con Luhn y regex de email y documento en `lake/` (salvo la zona de red), `runs/` y `state/` (logs y ledger).

## Criterios
- **AC-1** Dado un PAN válido plantado en silver o un email en `runs/`, cuando corre V3, entonces FAIL con la ubicación.
- **AC-2** Dado el pipeline normal, cuando corre V3, entonces PASS, sin falsos positivos de UUIDs, hashes o floats.

## Fuera de alcance
- Prevención de fuga de datos (DLP) sobre repositorios de código.
