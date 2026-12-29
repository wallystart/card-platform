-- Tipos de cambio SINTÉTICOS por día (unidades de moneda local por USD).
select cast(date as date) as date, currency, country, regime, official_rate, parallel_rate, surcharge_pct
from {{ bronze('reference/fx_rates') }}
