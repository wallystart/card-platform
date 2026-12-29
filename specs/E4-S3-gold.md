# E4-S3 Gold

## Por qué
Negocio necesita KPIs confiables con una sola definición de cada concepto (el caso de "tres definiciones de activo").

## Qué
- `fct_card_spend_daily`, `fct_credit_portfolio`, `dim_customer` (única definición de cliente activo vía macro),
  `fct_program_kpis`, `fct_recon_daily`.

## Criterios
- **AC-1** Dado el SQL compilado, cuando busco la definición de cliente activo, entonces solo aparece en `dim_customer`, y
  un test falla si otro modelo la calcula por su cuenta.
- **AC-2** Dados los modelos gold, cuando leo sus metadatos, entonces todos tienen owner, dominio, descripción y término
  de glosario, y toda columna de dinero es entera.

## Fuera de alcance
- Métricas semánticas en una capa externa (MetricFlow).
