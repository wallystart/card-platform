# E2-S1 Entidades sintéticas

## Por qué
Sin usuarios, tarjetas, cuentas y comercios creíbles no hay nada que conciliar ni operar.

## Qué
- Usuarios (país, programa, KYC, score), cuentas con línea en moneda del programa, tarjetas (virtual/física),
  comercios (MCC, país, adquirente). Semilla determinística; volumen por parámetro (`--users`, `--days`, `--scale big`).

## Criterios
- **AC-1** Dada una semilla y `--users N`, cuando genero, entonces hay N usuarios, N cuentas y N tarjetas, y cada cuenta
  usa la moneda de facturación de su programa resuelto.
- **AC-2** Dado un usuario de un país sin emisión local, cuando genero, entonces su cuenta factura en USD.

## Fuera de alcance
- Altas y bajas de usuarios durante la ventana.
