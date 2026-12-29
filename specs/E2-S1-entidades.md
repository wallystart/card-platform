# E2-S1 Entidades sintéticas

## Por qué
Sin usuarios, tarjetas, cuentas y comercios creíbles no hay nada que conciliar ni operar.

## Qué
- Usuarios con país, programa, KYC y score. Cuentas con línea en la moneda del programa. Tarjetas virtuales o físicas.
- Comercios con MCC, país y adquirente.
- Semilla determinística. El volumen es un parámetro: `--users`, `--days`, `--scale big`.

## Criterios
- **AC-1** Dada una semilla y `--users N`, cuando genero, entonces hay N usuarios, N cuentas y N tarjetas, y cada cuenta
  usa la moneda de facturación de su programa.
- **AC-2** Dado un usuario de un país sin emisión local, cuando genero, entonces su cuenta factura en USD.

## Fuera de alcance
- Altas y bajas de usuarios durante el horizonte generado.
