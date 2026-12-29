select statement_id, account_id, cast(cycle_end as date) as cycle_end, balance_minor, minimum_due_minor,
       interest_minor, cast(due_date as date) as due_date, currency
from {{ bronze('events/statement_issued') }}
