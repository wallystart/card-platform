-- Gasto con tarjeta por día, programa y moneda: nominal, en USD y en moneda local real (deflactada, base día 1).
with t as (
    select tr.auth_date as date, c.program_id, u.country, tr.billing_currency, tr.final_billing_amount_minor amt
    from {{ ref('transactions') }} tr
    join {{ ref('cards') }} c using (card_id)
    join {{ ref('users') }} u on u.user_id = c.user_id
    where tr.auth_status = 'APPROVED'
)
select
    t.date, t.program_id, t.country, t.billing_currency,
    count(*) as transactions,
    cast(sum(t.amt) as bigint) as spend_minor,
    cast(sum({{ to_usd_minor('t.amt', 't.billing_currency', 'fx.official_rate') }}) as bigint) as spend_usd_minor,
    cast(round(sum(t.amt) / max(fx.deflator)) as bigint) as spend_real_minor
from t
join {{ ref('dim_fx_inflation') }} fx on fx.date = t.date and fx.currency = t.billing_currency
group by 1, 2, 3, 4
