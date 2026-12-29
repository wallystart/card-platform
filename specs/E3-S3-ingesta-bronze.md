# E3-S3 Ingesta a Bronze

## Por qué
Bronze es la copia fiel y auditable de lo que llegó, ya validado contra contrato y sin PAN.

## Qué
- Valida, tokeniza, agrega `_ingested_at`, `_source`, `_contract_version`, `_run_id`, `_region`; Parquet por fecha.
- Inválido → `lake/_dlq/` con motivo; drift incompatible → DLQ + alerta para Lupa.
- Idempotente (borrar-y-reescribir partición) e incremental (marca de agua); dedupe por `event_id`.

## Criterios
- **AC-1** Dado un día ya ingerido, cuando lo re-ingiero, entonces los conteos de bronze no cambian y no hay
  `event_id` repetidos.
- **AC-2** Dado un evento con drift incompatible, cuando ingiero, entonces va a la DLQ con motivo
  `schema_drift_incompatible` y hay una alerta para Lupa.
- **AC-3** Dado un mismo `event_id` publicado desde dos regiones, cuando ingiero, entonces queda una sola vez en bronze
  y el descarte queda registrado.

## Fuera de alcance
- Streaming (la ingesta es por lote diario).
