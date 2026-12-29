# E6-S3 Consola de operaciones

## Por qué
Atención al cliente busca usuarios, ve el estado de conciliación y bloquea tarjetas, con auditoría.

## Qué
- Streamlit: buscar por usuario, últimos 4 o `card_id`; ver transacciones y su conciliación; ver las excepciones
  abiertas del usuario.
- Bloquear y desbloquear tarjetas con motivo y operador obligatorios.
- Cada acción queda auditada y vuelve al pipeline como `ops_event`.

## Criterios
- **AC-1** Dado un bloqueo de tarjeta desde la consola, cuando consulto la API, entonces la tarjeta figura bloqueada en la
  consulta siguiente; después de la próxima ejecución, silver la refleja y la fuente vuelve a ser silver.
- **AC-2** Dado un bloqueo de tarjeta sin motivo u operador, cuando lo intento, entonces la consola lo rechaza; uno
  válido deja auditoría.
- **AC-3** Dada la consola, cuando la abro con un usuario, entonces renderiza sin errores y nunca muestra un PAN.

## Fuera de alcance
- Roles y permisos de operadores.
