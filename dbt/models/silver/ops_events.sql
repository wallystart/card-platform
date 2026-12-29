-- Acciones de consola aceptadas (v1). Las v2 incompatibles están en la DLQ hasta que se migren.
select
    event_id,
    event_type,
    cast(event_ts as timestamp) as event_ts,
    cast(cast(event_ts as timestamp) as date) as event_date,
    card_id,
    user_id,
    actor,
    reason,
    amount_minor,
    currency,
    _contract_version as contract_version
from {{ bronze('events/ops_event') }}
