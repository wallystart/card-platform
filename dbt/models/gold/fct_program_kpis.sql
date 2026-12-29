-- KPIs por programa y país. "Activos" sale de dim_customer.is_active (no se recalcula acá).
with cust as (
    select program_id, count(*) customers, count(*) filter (where is_active) active_customers
    from {{ ref('dim_customer') }} group by 1
),
tx as (
    select c.program_id, count(*) auths, count(*) filter (where t.auth_status in ('APPROVED','REVERSED')) approved
    from {{ ref('transactions') }} t join {{ ref('cards') }} c using (card_id) group by 1
),
spend as (
    select program_id, cast(sum(spend_minor) as bigint) spend_minor, cast(sum(spend_usd_minor) as bigint) spend_usd_minor
    from {{ ref('fct_card_spend_daily') }} group by 1
),
rt as (
    select c.program_id,
           count(*) filter (where r.state = 'SETTLED') settled,
           count(*) filter (where r.presentment_id is not null) presented
    from {{ recon('recon_transactions') }} r join {{ ref('cards') }} c using (card_id) group by 1
),
ex as (
    select c.program_id, count(*) open_exceptions, cast(sum(e.amount_at_risk_usd_minor) as bigint) amount_at_risk_usd_minor
    from {{ recon('recon_exceptions') }} e join {{ ref('cards') }} c using (card_id)
    where e.status = 'open' group by 1
),
cp as (
    select program_id, round(sum(accounts_dpd30p) / sum(accounts), 4) dpd30p_rate
    from {{ ref('fct_credit_portfolio') }}
    where date = (select max(date) from {{ ref('fct_credit_portfolio') }}) group by 1
)
select
    p.program_id, p.country, p.billing_currency, p.settlement_rail, p.status as program_status,
    coalesce(cust.customers, 0) customers, coalesce(cust.active_customers, 0) active_customers,
    round(tx.approved / nullif(tx.auths, 0), 4) approval_rate,
    coalesce(spend.spend_minor, 0) spend_minor, coalesce(spend.spend_usd_minor, 0) spend_usd_minor,
    round(rt.settled / nullif(rt.presented, 0), 4) reconciled_rate,
    coalesce(ex.open_exceptions, 0) open_exceptions, coalesce(ex.amount_at_risk_usd_minor, 0) amount_at_risk_usd_minor,
    cp.dpd30p_rate
from {{ ref('programs') }} p
left join cust using (program_id)
left join tx using (program_id)
left join spend using (program_id)
left join rt using (program_id)
left join ex using (program_id)
left join cp using (program_id)
