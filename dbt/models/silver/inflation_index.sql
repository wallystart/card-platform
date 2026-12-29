-- Índice de inflación SINTÉTICO (base 100 el primer día).
select cast(date as date) as date, country, currency, monthly_pct, "index" as cpi_index
from {{ bronze('reference/inflation_index') }}
