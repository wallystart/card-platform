-- AR: gasto nominal vs real (pesos del primer día) vs USD, por día y por mes. Inflación SINTÉTICA.
with d as (
    select date, cast(sum(spend_minor) as bigint) nominal_ars_minor, cast(sum(spend_real_minor) as bigint) real_ars_minor,
           cast(sum(spend_usd_minor) as bigint) usd_minor
    from {{ ref('fct_card_spend_daily') }} where country = 'AR' group by 1
)
select 'dia' as periodo_tipo, cast(date as varchar) as periodo, nominal_ars_minor, real_ars_minor, usd_minor,
       round(1 - real_ars_minor / nominal_ars_minor, 4) as erosion_inflacion
from d
union all
select 'mes', strftime(date, '%Y-%m'), cast(sum(nominal_ars_minor) as bigint), cast(sum(real_ars_minor) as bigint), cast(sum(usd_minor) as bigint),
       round(1 - sum(real_ars_minor) / cast(sum(nominal_ars_minor) as bigint), 4)
from d group by 2
