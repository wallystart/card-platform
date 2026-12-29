-- Plan de cuotas: una fila por cuota de cada compra aprobada en cuotas (no reversada). Cuota = total / n (resto en la
-- última, para que la suma sea exacta en unidad mínima).
with t as (
    select auth_id, account_id, billing_currency, final_billing_amount_minor total, installments n, auth_date
    from {{ ref('transactions') }} where installments > 1 and auth_status = 'APPROVED'
)
select
    auth_id || '-' || k as installment_id, auth_id, account_id, billing_currency as currency, k as installment_number,
    n as installments,
    case when k < n then total // n else total - (total // n) * (n - 1) end as amount_minor,
    cast(auth_date + to_months(k) as date) as due_month
from t, range(1, 1 + 48) r(k)
where k <= n
