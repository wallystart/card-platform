# E3-S2 Token vault

## Por qué
Tokenizar antes de bronze deja el lakehouse fuera del alcance de PCI DSS (el estándar de seguridad de datos de
tarjetas): el PAN nunca entra.

## Qué
- HMAC-SHA256 con la clave en `$CARDPLAT_VAULT_KEY` o en `~/.config/cardplat/vault.key`, nunca en el repo. El resultado
  es un token de tarjeta estable, más el BIN y los últimos 4.
- El vault está en `state/vault.db`, separado del lake.

## Criterios
- **AC-1** Dado el mismo PAN, cuando tokenizo dos veces (incluso con vaults distintos y la misma clave), entonces
  obtengo el mismo token de tarjeta; con otra clave, otro token de tarjeta.
- **AC-2** Dado bronze, cuando escaneo todos sus valores con Luhn, entonces no hay PAN, y el token de tarjeta no
  contiene el PAN.

## Fuera de alcance
- Detokenización y HSM.
