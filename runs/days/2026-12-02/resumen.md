# Resumen diario — 2026-12-02

Cada número viene con el SQL que lo produjo. Datos sintéticos.
> Resumen generado por reglas: ver tablas; todos los números tienen su SQL.


## Autorizaciones aprobadas del día (por moneda)

| billing_currency | n | monto_minor |
|---|---|---|
| ARS | 356 | 833303925 |
| BRL | 255 | 2645585 |
| COP | 162 | 1517010560 |
| MXN | 296 | 12298344 |
| USD | 126 | 255166 |

```sql
select billing_currency, count(*) n, sum(final_billing_amount_minor) monto_minor from read_parquet('lake/silver/transactions.parquet') where auth_date = date '2026-12-02' and auth_status='APPROVED' group by 1 order by 1
```

## Excepciones abiertas por tipo

| type | n | usd |
|---|---|---|
| AMBIGUOUS | 13 | 222.21 |
| ORPHAN_PRESENTMENT | 4 | 101.72 |
| AMOUNT_MISMATCH_TIP | 20 | 36.86 |
| REVERSAL_WITHOUT_AUTH | 5 | 11.57 |
| AMOUNT_MISMATCH_FX | 3 | 0.02 |

```sql
select type, count(*) n, sum(amount_at_risk_usd_minor)/100.0 usd from read_parquet('lake/recon/recon_exceptions.parquet') where status='open' group by 1 order by 3 desc
```

## Transacciones conciliadas (SETTLED) / presentadas

| settled | presentadas |
|---|---|
| 329 | 1178 |

```sql
select count(*) filter (where state='SETTLED') settled, count(*) filter (where presentment_id is not null) presentadas from read_parquet('lake/recon/recon_transactions.parquet')
```

**Confianza del día:** 0.279 (tests 1.000 × conciliado 0.279)

## Métricas del diccionario (vía MCP del catálogo)

| métrica | valor | confianza | owner |
|---|---|---|---|
