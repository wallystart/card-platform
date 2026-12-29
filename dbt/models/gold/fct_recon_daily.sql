-- Estado de conciliación por día de autorización y moneda (sale de la conciliación de 3 vías).
select cast(auth_date as date) as date, billing_currency, state, count(*) as transactions,
       cast(sum(billing_amount_minor) as bigint) as amount_minor
from {{ recon('recon_transactions') }}
group by 1, 2, 3
