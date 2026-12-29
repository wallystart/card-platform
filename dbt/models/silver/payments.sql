select payment_id, account_id, cast(cast(event_ts as timestamp) as date) as payment_date, amount_minor, currency, channel
from {{ bronze('events/payment_received') }}
