-- Tipos de cambio e inflación SINTÉTICOS por día y moneda, con deflactor base = primer día de la serie.
with f as (select * from {{ ref('fx_rates') }}),
i as (select * from {{ ref('inflation_index') }}),
base as (select currency, cpi_index as base_index from i qualify row_number() over (partition by currency order by date) = 1)
select
    f.date, f.currency, f.country, f.regime, f.official_rate, f.parallel_rate,
    round(f.parallel_rate / f.official_rate - 1, 4) as brecha,
    coalesce(i.cpi_index, 100.0) as cpi_index,
    coalesce(i.cpi_index / base.base_index, 1.0) as deflator
from f
left join i using (date, currency)
left join base using (currency)
