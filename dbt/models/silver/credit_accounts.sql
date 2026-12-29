select account_id, user_id, program_id, currency, credit_line_minor, cycle_day, status,
       cast(opened_date as date) as opened_date
from {{ bronze('entities/accounts') }}
