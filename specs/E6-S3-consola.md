# E6-S3 Consola de operaciones

## Por qué
Atención al cliente necesita buscar, ver estado de conciliación y bloquear tarjetas, con auditoría.

## Qué
- Streamlit: buscar por usuario/últimos 4/card_id, ver transacciones y conciliación, bloquear/desbloquear con motivo y
  operador obligatorios, ver excepciones abiertas del usuario. Cada acción queda auditada y vuelve al pipeline como
  `ops_event`.

## Criterios
- **AC-1** Dado un bloqueo desde la consola, cuando consulto la API, entonces la tarjeta figura bloqueada al instante, y
  después de la próxima corrida silver la refleja y la fuente vuelve a ser silver.
- **AC-2** Dado un bloqueo sin motivo u operador, cuando lo intento, entonces se rechaza; uno válido deja auditoría.
- **AC-3** Dada la consola, cuando la abro con un usuario, entonces renderiza sin errores y nunca muestra un PAN.

## Fuera de alcance
- Roles y permisos de operadores.
