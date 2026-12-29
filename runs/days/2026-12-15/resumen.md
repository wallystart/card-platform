# Resumen diario — 2026-12-15

Cada número viene con el SQL que lo produjo. Datos sintéticos.
> Resumen generado por reglas: ver tablas; todos los números tienen su SQL.


## Autorizaciones aprobadas del día (por moneda)

| billing_currency | n | monto_minor |
|---|---|---|

```sql
select billing_currency, count(*) n, sum(final_billing_amount_minor) monto_minor from read_parquet('lake/silver/transactions.parquet') where auth_date = date '2026-12-15' and auth_status='APPROVED' group by 1 order by 1
```

## Excepciones abiertas por tipo

| type | n | usd |
|---|---|---|
| USDC_MISSING | 2 | 3,028.37 |
| AMBIGUOUS | 81 | 1,413.18 |
| ORPHAN_PRESENTMENT | 24 | 1,067.17 |
| MISSING_PRESENTMENT | 44 | 879.03 |
| SETTLEMENT_SHORT | 5 | 674.68 |
| DUPLICATE_PRESENTMENT | 23 | 480.66 |
| AMOUNT_MISMATCH_TIP | 114 | 212.08 |
| REVERSAL_WITHOUT_AUTH | 11 | 26.81 |
| AMOUNT_MISMATCH_FX | 25 | 0.82 |
| USDC_AMOUNT_DIFF | 1 | 0.30 |
| AMOUNT_MISMATCH_UNEXPLAINED | 5 | 0.21 |
| SCHEMA_DRIFT | 21 | 0.00 |

```sql
select type, count(*) n, sum(amount_at_risk_usd_minor)/100.0 usd from read_parquet('lake/recon/recon_exceptions.parquet') where status='open' group by 1 order by 3 desc
```

## Transacciones conciliadas (SETTLED) / presentadas

| settled | presentadas |
|---|---|
| 6220 | 7658 |

```sql
select count(*) filter (where state='SETTLED') settled, count(*) filter (where presentment_id is not null) presentadas from read_parquet('lake/recon/recon_transactions.parquet')
```

**Confianza del día:** 0.812 (tests 1.000 × conciliado 0.812)

## Métricas del diccionario (vía MCP del catálogo)

| métrica | valor | confianza | owner |
|---|---|---|---|
