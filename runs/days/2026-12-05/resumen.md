# Resumen diario — 2026-12-05

Cada número viene con el SQL que lo produjo. Datos sintéticos.
> Resumen generado por reglas: ver tablas; todos los números tienen su SQL.


## Autorizaciones aprobadas del día (por moneda)

| billing_currency | n | monto_minor |
|---|---|---|
| ARS | 323 | 767544574 |
| BRL | 218 | 2472301 |
| COP | 133 | 1136789143 |
| MXN | 283 | 11284197 |
| USD | 117 | 229745 |

```sql
select billing_currency, count(*) n, sum(final_billing_amount_minor) monto_minor from read_parquet('lake/silver/transactions.parquet') where auth_date = date '2026-12-05' and auth_status='APPROVED' group by 1 order by 1
```

## Excepciones abiertas por tipo

| type | n | usd |
|---|---|---|
| AMBIGUOUS | 41 | 804.05 |
| ORPHAN_PRESENTMENT | 15 | 733.41 |
| SETTLEMENT_SHORT | 2 | 376.83 |
| DUPLICATE_PRESENTMENT | 10 | 178.26 |
| AMOUNT_MISMATCH_TIP | 61 | 120.17 |
| REVERSAL_WITHOUT_AUTH | 8 | 17.54 |
| AMOUNT_MISMATCH_FX | 15 | 0.47 |
| AMOUNT_MISMATCH_UNEXPLAINED | 4 | 0.19 |
| SCHEMA_DRIFT | 19 | 0.00 |

```sql
select type, count(*) n, sum(amount_at_risk_usd_minor)/100.0 usd from read_parquet('lake/recon/recon_exceptions.parquet') where status='open' group by 1 order by 3 desc
```

## Transacciones conciliadas (SETTLED) / presentadas

| settled | presentadas |
|---|---|
| 2681 | 4383 |

```sql
select count(*) filter (where state='SETTLED') settled, count(*) filter (where presentment_id is not null) presentadas from read_parquet('lake/recon/recon_transactions.parquet')
```

**Confianza del día:** 0.612 (tests 1.000 × conciliado 0.612)

## Métricas del diccionario (vía MCP del catálogo)

| métrica | valor | confianza | owner |
|---|---|---|---|
