# Escenario `inflation_spike` — diff de configuraciones

Pico inflacionario: AR 12% mensual y BR 2.5% mensual desde el día 2 (valores sintéticos).

| día | país | campo | antes | después |
|---|---|---|---|---|
| 2 | AR | line_indexation_monthly_pct | 4.0 | 12.0 |
| 2 | BR | line_indexation_monthly_pct | None | 2.5 |
| 2 | BR | conflicts | ['COST_METRIC_MISMATCH', 'INSTALLMENTS_EXPECTED_INTEREST_FREE', 'KYC_BELOW_MARKET'] | ['COST_METRIC_MISMATCH', 'INSTALLMENTS_EXPECTED_INTEREST_FREE', 'KYC_BELOW_MARKET', 'CREDIT_LINE_EROSION_BY_INFLATION'] |
