-- Presentaciones de la red, ya tokenizadas, con la tarjeta interna resuelta por token.
select
    p.presentment_id,
    nullif(p.auth_ref, '') as auth_ref,
    p.pan_token,
    p.bin,
    p.last4,
    t.card_id,
    p.merchant_id,
    p.mcc,
    cast(p.txn_date as date) as txn_date,
    cast(p.presentment_date as date) as presentment_date,
    p.txn_amount_minor,
    p.txn_currency,
    p.billing_amount_minor,
    p.billing_currency,
    p.interchange_fee_minor,
    p.batch_id
from {{ bronze('presentments') }} p
left join {{ bronze('card_tokens') }} t using (pan_token)
