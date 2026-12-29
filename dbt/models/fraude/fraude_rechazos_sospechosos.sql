-- GENERADO desde domains/fraude.yaml por cardplat.platform.domains — no editar a mano.
-- Autorizaciones rechazadas por sospecha de fraude, por día y MCC.
select auth_date, mcc, count(*) as rechazos, cast(sum(billing_amount_minor) as bigint) as monto_minor
from {{ ref('transactions') }}
where decline_reason = 'suspected_fraud'
group by 1, 2
