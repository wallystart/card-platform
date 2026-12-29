# E3-S3 Ingesta a bronze

## Por qué
Bronze es la copia fiel y auditable de lo que llegó, ya validada contra su contrato y sin PAN.

## Qué
- La ingesta valida y tokeniza. Agrega `_ingested_at`, `_source`, `_contract_version`, `_run_id` y `_region`. Escribe
  Parquet por fecha.
- Lo inválido va a `lake/_dlq/` con su motivo. El drift incompatible va a la DLQ y deja una alerta (evento del
  ledger) para Lupa.
- Idempotente (borrar y reescribir la partición) e incremental (marca de agua). Deduplicación por `event_id`.

## Criterios
- **AC-1** Dado un día ya ingerido, cuando lo vuelvo a ingerir, entonces los conteos de bronze no cambian y no hay
  `event_id` repetidos.
- **AC-2** Dado un evento con drift incompatible, cuando ingiero, entonces va a la DLQ con motivo
  `schema_drift_incompatible` y hay una alerta para Lupa.
- **AC-3** Dado un mismo `event_id` publicado desde dos regiones, cuando ingiero, entonces queda una sola vez en bronze
  y el descarte queda registrado.

## Fuera de alcance
- Streaming: la ingesta es por lote diario de archivos.
