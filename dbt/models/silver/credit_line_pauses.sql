select event_id, account_id, cast(event_ts as timestamp) as paused_at, dpd, reason
from {{ bronze('events/credit_line_paused') }}
