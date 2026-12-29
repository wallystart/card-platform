# Resumen diario — 2026-12-12

Cada número viene con el SQL que lo produjo. Datos sintéticos.
> Resumen generado por reglas: ver tablas; todos los números tienen su SQL.


## Autorizaciones aprobadas del día (por moneda)

| billing_currency | n | monto_minor |
|---|---|---|

```sql
select billing_currency, count(*) n, sum(final_billing_amount_minor) monto_minor from read_parquet('lake/silver/transactions.parquet') where auth_date = date '2026-12-12' and auth_status='APPROVED' group by 1 order by 1
```

## Excepciones abiertas por tipo

| type | n | usd |
|---|---|---|
| USDC_MISSING | 1 | 2,010.48 |
| ORPHAN_PRESENTMENT | 24 | 1,271.90 |
| MISSING_PRESENTMENT | 44 | 711.59 |
| DUPLICATE_PRESENTMENT | 23 | 439.58 |
| AMOUNT_MISMATCH_TIP | 115 | 228.28 |
| SETTLEMENT_SHORT | 3 | 219.89 |
| REVERSAL_WITHOUT_AUTH | 11 | 26.81 |
| USDC_AMOUNT_DIFF | 1 | 3.67 |
| AMOUNT_MISMATCH_FX | 21 | 0.69 |
| SCHEMA_DRIFT | 21 | 0.00 |

```sql
select type, count(*) n, sum(amount_at_risk_usd_minor)/100.0 usd from read_parquet('lake/recon/recon_exceptions.parquet') where status='open' group by 1 order by 3 desc
```

## Transacciones conciliadas (SETTLED) / presentadas

| settled | presentadas |
|---|---|
| 7077 | 7709 |

```sql
select count(*) filter (where state='SETTLED') settled, count(*) filter (where presentment_id is not null) presentadas from read_parquet('lake/recon/recon_transactions.parquet')
```

**Confianza del día:** 0.918 (tests 1.000 × conciliado 0.918)

## Métricas del diccionario (vía MCP del catálogo)

| métrica | valor | confianza | owner |
|---|---|---|---|
