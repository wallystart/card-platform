# E6-S2 Webhooks salientes

## Por qué
Los clientes se enteran de transacciones procesadas, reversadas y pausas de línea sin consultar periódicamente.

## Qué
- `transaction.processed`, `transaction.reversed` y `credit_line.paused` a una URL configurable.
- Firma HMAC, reintentos con espera exponencial (backoff) y bitácora de entregas.

## Criterios
- **AC-1** Dado un evento, cuando la plataforma lo envía a un receptor que verifica la firma, entonces el receptor lo
  acepta; con otra clave lo rechaza (401).
- **AC-2** Dado un receptor que falla 2 veces, cuando envío, entonces hay 3 intentos con esperas crecientes y la bitácora
  los registra; reenviar lo ya entregado no genera intentos nuevos.

## Fuera de alcance
- Cola persistente de reintentos entre procesos.
