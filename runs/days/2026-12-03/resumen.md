# Resumen diario — 2026-12-03

Cada número viene con el SQL que lo produjo. Datos sintéticos.
> Resumen generado por reglas: ver tablas; todos los números tienen su SQL.


## Autorizaciones aprobadas del día (por moneda)

| billing_currency | n | monto_minor |
|---|---|---|
| ARS | 300 | 744289433 |
| BRL | 235 | 2625370 |
| COP | 145 | 1219453403 |
| MXN | 281 | 11183931 |
| USD | 143 | 289744 |

```sql
select billing_currency, count(*) n, sum(final_billing_amount_minor) monto_minor from read_parquet('lake/silver/transactions.parquet') where auth_date = date '2026-12-03' and auth_status='APPROVED' group by 1 order by 1
```

## Excepciones abiertas por tipo

| type | n | usd |
|---|---|---|
| AMBIGUOUS | 23 | 527.46 |
| ORPHAN_PRESENTMENT | 6 | 236.69 |
| AMOUNT_MISMATCH_TIP | 36 | 61.59 |
| DUPLICATE_PRESENTMENT | 4 | 57.60 |
| REVERSAL_WITHOUT_AUTH | 7 | 17.02 |
| AMOUNT_MISMATCH_FX | 7 | 0.20 |
| AMOUNT_MISMATCH_UNEXPLAINED | 2 | 0.12 |
| SCHEMA_DRIFT | 1 | 0.00 |

```sql
select type, count(*) n, sum(amount_at_risk_usd_minor)/100.0 usd from read_parquet('lake/recon/recon_exceptions.parquet') where status='open' group by 1 order by 3 desc
```

## Transacciones conciliadas (SETTLED) / presentadas

| settled | presentadas |
|---|---|
| 1156 | 2235 |

```sql
select count(*) filter (where state='SETTLED') settled, count(*) filter (where presentment_id is not null) presentadas from read_parquet('lake/recon/recon_transactions.parquet')
```

**Confianza del día:** 0.517 (tests 1.000 × conciliado 0.517)

## Métricas del diccionario (vía MCP del catálogo)

| métrica | valor | confianza | owner |
|---|---|---|---|
