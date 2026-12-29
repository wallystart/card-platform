-- Cartera de crédito por día y programa: saldo, línea usada, mora por tramo, líneas pausadas.
select
    date, program_id, currency,
    count(*) as accounts,
    cast(sum(balance_minor) as bigint) as balance_minor,
    cast(sum(credit_line_minor) as bigint) as line_minor,
    round(sum(balance_minor) / nullif(cast(sum(credit_line_minor) as bigint), 0), 4) as utilization,
    cast(sum(balance_minor) filter (where dpd_bucket = 'al_dia') as bigint) as balance_current_minor,
    cast(sum(balance_minor) filter (where dpd_bucket = '1-30') as bigint) as balance_1_30_minor,
    cast(sum(balance_minor) filter (where dpd_bucket = '31-60') as bigint) as balance_31_60_minor,
    cast(sum(balance_minor) filter (where dpd_bucket = '61-90') as bigint) as balance_61_90_minor,
    cast(sum(balance_minor) filter (where dpd_bucket = '90+') as bigint) as balance_90p_minor,
    count(*) filter (where dpd > 30) as accounts_dpd30p,
    count(*) filter (where line_paused) as accounts_paused
from {{ ref('credit_positions') }}
group by 1, 2, 3
