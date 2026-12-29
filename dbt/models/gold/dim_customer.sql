-- Dimensión cliente con la ÚNICA definición de "cliente activo" (macro is_active_customer).
with last_txn as (
    select c.user_id, max(t.auth_date) as last_approved_txn_date
    from {{ ref('transactions') }} t join {{ ref('cards') }} c using (card_id)
    where t.auth_status = 'APPROVED' group by 1
),
card as (select user_id, max(status) as card_status from {{ ref('cards') }} group by 1)
select
    u.user_id, u.country, u.program_id, u.kyc_level, u.credit_score, u.created_date,
    l.last_approved_txn_date, card.card_status,
    {{ is_active_customer('l.last_approved_txn_date', 'card.card_status', as_of()) }} as is_active,
    {{ as_of() }} as as_of
from {{ ref('users') }} u
left join last_txn l using (user_id)
left join card using (user_id)
