# Resumen diario — 2026-12-06

Cada número viene con el SQL que lo produjo. Datos sintéticos.
> Resumen generado por reglas: ver tablas; todos los números tienen su SQL.


## Autorizaciones aprobadas del día (por moneda)

| billing_currency | n | monto_minor |
|---|---|---|
| ARS | 358 | 794821295 |
| BRL | 222 | 2125900 |
| COP | 149 | 1108351975 |
| MXN | 288 | 11033216 |
| USD | 112 | 222492 |

```sql
select billing_currency, count(*) n, sum(final_billing_amount_minor) monto_minor from read_parquet('lake/silver/transactions.parquet') where auth_date = date '2026-12-06' and auth_status='APPROVED' group by 1 order by 1
```

## Excepciones abiertas por tipo

| type | n | usd |
|---|---|---|
| AMBIGUOUS | 46 | 852.71 |
| ORPHAN_PRESENTMENT | 16 | 786.17 |
| SETTLEMENT_SHORT | 2 | 376.83 |
| MISSING_PRESENTMENT | 11 | 346.86 |
| DUPLICATE_PRESENTMENT | 13 | 285.45 |
| AMOUNT_MISMATCH_TIP | 73 | 142.14 |
| REVERSAL_WITHOUT_AUTH | 10 | 22.34 |
| AMOUNT_MISMATCH_FX | 18 | 0.51 |
| AMOUNT_MISMATCH_UNEXPLAINED | 5 | 0.21 |
| SCHEMA_DRIFT | 19 | 0.00 |

```sql
select type, count(*) n, sum(amount_at_risk_usd_minor)/100.0 usd from read_parquet('lake/recon/recon_exceptions.parquet') where status='open' group by 1 order by 3 desc
```

## Transacciones conciliadas (SETTLED) / presentadas

| settled | presentadas |
|---|---|
| 3749 | 5403 |

```sql
select count(*) filter (where state='SETTLED') settled, count(*) filter (where presentment_id is not null) presentadas from read_parquet('lake/recon/recon_transactions.parquet')
```

**Confianza del día:** 0.694 (tests 1.000 × conciliado 0.694)

## Métricas del diccionario (vía MCP del catálogo)

| métrica | valor | confianza | owner |
|---|---|---|---|
