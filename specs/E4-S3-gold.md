# E4-S3 Gold

## Por qué
El equipo de negocio necesita KPIs confiables con una sola definición de cada concepto (el caso de "tres definiciones de
cliente activo").

## Qué
- `fct_card_spend_daily`, `fct_credit_portfolio`, `dim_customer` (única definición de cliente activo, por la macro
  `is_active_customer`), `fct_program_kpis`, `fct_recon_daily`.

## Criterios
- **AC-1** Dado el SQL compilado, cuando busco la definición de cliente activo, entonces solo aparece en `dim_customer`, y
  un test falla si otro modelo la calcula por su cuenta.
- **AC-2** Dados los modelos gold, cuando leo sus metadatos, entonces todos tienen dueño, dominio, descripción y término
  de glosario, y toda columna de dinero es entera.

## Fuera de alcance
- Métricas semánticas en una capa externa (MetricFlow).
