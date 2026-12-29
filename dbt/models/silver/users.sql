select user_id, country, program_id, kyc_level, credit_score, cast(created_date as date) as created_date, status
from {{ bronze('entities/users') }}
