-- Tarjetas con estado vigente: el último bloqueo/desbloqueo de consola gana.
with last_op as (
    select card_id, event_type, reason, event_ts,
           row_number() over (partition by card_id order by event_ts desc, event_id desc) as rn
    from {{ ref('ops_events') }}
    where event_type in ('card_blocked', 'card_unblocked')
)
select
    c.card_id,
    c.user_id,
    c.account_id,
    c.program_id,
    c.card_type,
    cast(c.issued_date as date) as issued_date,
    t.pan_token,
    t.last4,
    case when l.event_type = 'card_blocked' then 'blocked' else 'active' end as status,
    case when l.event_type = 'card_blocked' then l.reason end as block_reason,
    l.event_ts as status_changed_at
from {{ bronze('entities/cards') }} c
left join {{ bronze('card_tokens') }} t using (card_id)
left join last_op l on l.card_id = c.card_id and l.rn = 1
