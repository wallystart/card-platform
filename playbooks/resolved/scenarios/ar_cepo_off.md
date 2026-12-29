# Escenario `ar_cepo_off` — diff de configuraciones

AR levanta el control cambiario el día 3; la tasa única converge al paralelo (valores sintéticos).

| día | país | campo | antes | después |
|---|---|---|---|---|
| 3 | AR | initial_line_minor | 36000000 | 43200000 |
| 3 | AR | conflicts | ['FX_PRICING_IN_CONTROLLED_MARKET', 'COST_METRIC_MISMATCH', 'INSTALLMENTS_EXPECTED_INTEREST_FREE', 'KYC_BELOW_MARKET', 'CREDIT_LINE_EROSION_BY_INFLATION'] | ['COST_METRIC_MISMATCH', 'INSTALLMENTS_EXPECTED_INTEREST_FREE', 'KYC_BELOW_MARKET', 'CREDIT_LINE_EROSION_BY_INFLATION'] |
