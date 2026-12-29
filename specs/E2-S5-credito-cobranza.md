# E2-S5 Crédito y cobranza

## Por qué
QuickBite vende crédito: sin estados de cuenta, pagos y mora no hay cartera que medir ni cobranza que operar.

## Qué
- Estados de cuenta por ciclo y cuotas.
- Pagos: total, mínimo, parcial, tarde o ninguno.
- Mora por tramos y posiciones diarias del motor de crédito.
- Pausa de línea y bloqueo de tarjeta por mora, según `days_to_block` del playbook de cliente.

## Criterios
- **AC-1** Dada la generación, cuando leo silver, entonces hay estados de cuenta, pagos y posiciones diarias con tramos
  de mora válidos y montos enteros.
- **AC-2** Dada una cuenta que llega a `days_to_block` días de mora, cuando genero, entonces hay un `credit_line_paused`
  y un `card_blocked` de `collections-engine` para su tarjeta.
- **AC-3** Dada una compra en N cuotas, cuando leo `silver.installments`, entonces hay N cuotas que suman exactamente el
  total (test dbt `assert_installments_sum_exact`).

## Fuera de alcance
- Cálculo regulatorio de intereses punitorios.
