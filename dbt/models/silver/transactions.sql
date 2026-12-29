-- Una fila por autorización: pedido + respuesta + incrementales + reversa, con estado unificado.
with req as (select * from {{ bronze('events/auth_request') }}),
resp as (select * from {{ bronze('events/auth_response') }}),
inc as (
    select auth_id, cast(sum(add_txn_amount_minor) as bigint) as inc_txn, cast(sum(add_billing_amount_minor) as bigint) as inc_bill,
           count(*) as n_inc, max(cast(event_ts as timestamp)) as inc_last_ts
    from {{ bronze('events/incremental_auth') }} group by 1
),
rev as (
    select auth_id, min(event_ts) as reversed_ts, cast(sum(reversal_amount_minor) as bigint) as reversed_amount_minor
    from {{ bronze('events/reversal') }} group by 1
)
select
    req.auth_id,
    req.card_id,
    req.account_id,
    req.merchant_id,
    req.mcc,
    req.merchant_country,
    cast(req.event_ts as timestamp) as auth_ts,
    cast(cast(req.event_ts as timestamp) as date) as auth_date,
    req.txn_currency,
    req.billing_currency,
    req.txn_amount_minor,
    req.billing_amount_minor,
    req.fx_rate,
    req.installments,
    req.entry_mode,
    req.wallet_type,
    req._contract_version as contract_version,
    resp.approved,
    resp.response_code,
    resp.decline_reason,
    resp.approval_code,
    coalesce(inc.inc_txn, 0) as incremental_txn_minor,
    coalesce(inc.inc_bill, 0) as incremental_billing_minor,
    inc.inc_last_ts as incremental_last_ts,  -- when the last increment arrived (it can be after the presentment)
    req.txn_amount_minor + coalesce(inc.inc_txn, 0) as final_txn_amount_minor,
    req.billing_amount_minor + coalesce(inc.inc_bill, 0) as final_billing_amount_minor,
    rev.reversed_ts is not null as reversed,
    cast(rev.reversed_ts as timestamp) as reversed_ts,
    case
        when resp.auth_id is null then 'NO_RESPONSE'
        when not resp.approved then 'DECLINED'
        when rev.reversed_ts is not null then 'REVERSED'
        else 'APPROVED'
    end as auth_status
from req
left join resp using (auth_id)
left join inc using (auth_id)
left join rev using (auth_id)
