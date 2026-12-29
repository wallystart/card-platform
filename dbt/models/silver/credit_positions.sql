-- Posición diaria por cuenta informada por el motor de crédito (saldo, mora, pausa de línea).
select cast(date as date) as date, account_id, program_id, currency, credit_line_minor, balance_minor,
       available_minor, minimum_due_minor, cast(due_date as date) as due_date, dpd, dpd_bucket, line_paused
from {{ bronze('credit_positions') }}
