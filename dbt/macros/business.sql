{#- Glosario: "cliente activo" = usuario con al menos una compra aprobada y no reversada en los últimos 30 días al
    corte y con su tarjeta no bloqueada. ÚNICA definición del proyecto: solo dim_customer la usa; el resto lee
    dim_customer.is_active (un test lo hace cumplir). -#}
{% macro is_active_customer(last_approved_txn_date, card_status, as_of) -%}
/* def:cliente_activo */ ({{ last_approved_txn_date }} is not null
  and {{ last_approved_txn_date }} > {{ as_of }} - interval 30 day
  and coalesce({{ card_status }}, 'active') <> 'blocked')
{%- endmacro %}

{#- Fecha de corte de gold: último día con autorizaciones. -#}
{% macro as_of() -%}
(select max(auth_date) from {{ ref('transactions') }})
{%- endmacro %}

{#- Exponente ISO 4217 (unidad mínima). -#}
{% macro ccy_exp(col) -%}
case {{ col }} when 'CLP' then 0 else 2 end
{%- endmacro %}

{#- Convierte unidad mínima de `ccy` a centavos de USD con la tasa del día (sintética). -#}
{% macro to_usd_minor(amount, ccy, rate) -%}
cast(round({{ amount }} / pow(10, {{ ccy_exp(ccy) }}) / {{ rate }} * 100) as bigint)
{%- endmacro %}
