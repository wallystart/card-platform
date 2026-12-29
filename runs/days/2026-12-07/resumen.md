# Resumen diario — 2026-12-07

Cada número viene con el SQL que lo produjo. Datos sintéticos.
> Resumen generado por reglas: ver tablas; todos los números tienen su SQL.


## Autorizaciones aprobadas del día (por moneda)

| billing_currency | n | monto_minor |
|---|---|---|
| ARS | 324 | 758481375 |
| BRL | 240 | 2392916 |
| COP | 164 | 1404595124 |
| MXN | 279 | 10950202 |
| USD | 117 | 224222 |

```sql
select billing_currency, count(*) n, sum(final_billing_amount_minor) monto_minor from read_parquet('lake/silver/transactions.parquet') where auth_date = date '2026-12-07' and auth_status='APPROVED' group by 1 order by 1
```

## Excepciones abiertas por tipo

| type | n | usd |
|---|---|---|
| AMBIGUOUS | 64 | 1,146.43 |
| ORPHAN_PRESENTMENT | 20 | 928.39 |
| MISSING_PRESENTMENT | 26 | 623.09 |
| SETTLEMENT_SHORT | 3 | 543.91 |
| DUPLICATE_PRESENTMENT | 17 | 407.09 |
| AMOUNT_MISMATCH_TIP | 86 | 164.15 |
| REVERSAL_WITHOUT_AUTH | 11 | 26.81 |
| AMOUNT_MISMATCH_FX | 21 | 0.71 |
| AMOUNT_MISMATCH_UNEXPLAINED | 5 | 0.21 |
| SCHEMA_DRIFT | 21 | 0.00 |

```sql
select type, count(*) n, sum(amount_at_risk_usd_minor)/100.0 usd from read_parquet('lake/recon/recon_exceptions.parquet') where status='open' group by 1 order by 3 desc
```

## Transacciones conciliadas (SETTLED) / presentadas

| settled | presentadas |
|---|---|
| 4313 | 6494 |

```sql
select count(*) filter (where state='SETTLED') settled, count(*) filter (where presentment_id is not null) presentadas from read_parquet('lake/recon/recon_transactions.parquet')
```

**Confianza del día:** 0.664 (tests 1.000 × conciliado 0.664)

## Métricas del diccionario (vía MCP del catálogo)

| métrica | valor | confianza | owner |
|---|---|---|---|
