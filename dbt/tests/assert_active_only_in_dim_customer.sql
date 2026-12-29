-- KPIs de activos tienen que coincidir con dim_customer (no hay segunda definición escondida).
select k.program_id
from {{ ref('fct_program_kpis') }} k
left join (select program_id, count(*) filter (where is_active) n from {{ ref('dim_customer') }} group by 1) d
  using (program_id)
where k.active_customers <> coalesce(d.n, 0)
