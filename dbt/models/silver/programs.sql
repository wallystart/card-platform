select program_id, client, country, market, billing_currency, settlement_rail, cost_disclosure_metric, apr_pct,
       disclosed_rate_pct, initial_line_minor, status, conflicts
from {{ bronze('reference/programs') }}
