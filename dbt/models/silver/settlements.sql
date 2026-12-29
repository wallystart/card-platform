select
    batch_id,
    cast(presentment_date as date) as presentment_date,
    cast(settlement_date as date) as settlement_date,
    currency,
    rail,
    presentment_count,
    gross_minor,
    fees_minor,
    net_minor
from {{ bronze('settlements') }}
