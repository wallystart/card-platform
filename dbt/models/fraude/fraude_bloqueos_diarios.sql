-- GENERADO desde domains/fraude.yaml por cardplat.platform.domains — no editar a mano.
-- Bloqueos de tarjeta por día y motivo (consola, call center y cobranza).
select event_date, reason, actor = 'collections-engine' as es_cobranza, count(*) as bloqueos
from {{ ref('ops_events') }}
where event_type = 'card_blocked'
group by 1, 2, 3
