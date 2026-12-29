# Resumen diario — 2026-12-04

Cada número viene con el SQL que lo produjo. Datos sintéticos.
> Resumen generado por reglas: ver tablas; todos los números tienen su SQL.


## Autorizaciones aprobadas del día (por moneda)

| billing_currency | n | monto_minor |
|---|---|---|
| ARS | 322 | 715197885 |
| BRL | 242 | 2445592 |
| COP | 140 | 1093567226 |
| MXN | 275 | 11246312 |
| USD | 111 | 217782 |

```sql
select billing_currency, count(*) n, sum(final_billing_amount_minor) monto_minor from read_parquet('lake/silver/transactions.parquet') where auth_date = date '2026-12-04' and auth_status='APPROVED' group by 1 order by 1
```

## Excepciones abiertas por tipo

| type | n | usd |
|---|---|---|
| AMBIGUOUS | 34 | 739.24 |
| ORPHAN_PRESENTMENT | 9 | 370.75 |
| DUPLICATE_PRESENTMENT | 7 | 104.54 |
| AMOUNT_MISMATCH_TIP | 52 | 91.62 |
| REVERSAL_WITHOUT_AUTH | 8 | 17.54 |
| AMOUNT_MISMATCH_FX | 13 | 0.41 |
| AMOUNT_MISMATCH_UNEXPLAINED | 3 | 0.15 |
| SCHEMA_DRIFT | 4 | 0.00 |

```sql
select type, count(*) n, sum(amount_at_risk_usd_minor)/100.0 usd from read_parquet('lake/recon/recon_exceptions.parquet') where status='open' group by 1 order by 3 desc
```

## Transacciones conciliadas (SETTLED) / presentadas

| settled | presentadas |
|---|---|
| 2190 | 3299 |

```sql
select count(*) filter (where state='SETTLED') settled, count(*) filter (where presentment_id is not null) presentadas from read_parquet('lake/recon/recon_transactions.parquet')
```

**Confianza del día:** 0.664 (tests 1.000 × conciliado 0.664)

## Métricas del diccionario (vía MCP del catálogo)

| métrica | valor | confianza | owner |
|---|---|---|---|
