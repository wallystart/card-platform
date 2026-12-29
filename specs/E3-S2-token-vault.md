# E3-S2 Token vault

## Por qué
Tokenizar antes de bronze deja el lakehouse fuera del alcance PCI: el PAN nunca entra.

## Qué
- HMAC-SHA256 con clave en `$CARDPLAT_VAULT_KEY` o `~/.config/cardplat/vault.key` (nunca en el repo) → token estable
  + BIN + últimos 4. Vault en `state/vault.db`, separado del lake.

## Criterios
- **AC-1** Dado el mismo PAN, cuando tokenizo dos veces (incluso con vaults distintos y la misma clave), entonces
  obtengo el mismo token; con otra clave, otro token.
- **AC-2** Dado bronze, cuando escaneo todos sus valores con Luhn, entonces no hay PAN, y el token no contiene el PAN.

## Fuera de alcance
- Detokenización y HSM.
