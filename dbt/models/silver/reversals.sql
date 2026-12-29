-- Reversas con indicador de si existe la autorización original.
select
    r.event_id,
    r.auth_id,
    cast(r.event_ts as timestamp) as reversal_ts,
    cast(cast(r.event_ts as timestamp) as date) as reversal_date,
    r.reversal_amount_minor,
    r.currency,
    r.reason,
    exists (select 1 from {{ bronze('events/auth_request') }} a where a.auth_id = r.auth_id) as has_auth
from {{ bronze('events/reversal') }} r
