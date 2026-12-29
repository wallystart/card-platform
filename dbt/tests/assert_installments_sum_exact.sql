-- La suma de cuotas de cada compra tiene que ser exactamente su total (dinero en enteros, sin pérdidas por redondeo).
select i.auth_id
from {{ ref('installments') }} i
join {{ ref('transactions') }} t using (auth_id)
group by i.auth_id, t.final_billing_amount_minor
having sum(i.amount_minor) <> t.final_billing_amount_minor
