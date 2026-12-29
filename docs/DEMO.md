# Demo de 5 minutos

Los datos, el cliente (QuickBite) y los parámetros de mercado son **sintéticos**.

Antes de empezar, corré `make demo` (≈4 min). Deja todo levantado:
- tablero: `http://127.0.0.1:8501`;
- consola: `http://127.0.0.1:8502`;
- API: `http://127.0.0.1:8600/docs`;
- catálogo: `state/catalog/index.html`, y OpenMetadata en `http://gilbert:8585`.

Las capturas están en `docs/img/`.

## 1. Playbook de QuickBite en AR con conflicto (40 s)
![Negocio](img/tablero_negocio.png)

- Mostrá `playbooks/resolved/conflicts.json` → `QuickBite_AR`.
- Decí: "QuickBite quiere precios en USD y AR tiene control cambiario: conflicto `FX_PRICING_IN_CONTROLLED_MARKET`
  `block`. El resolvedor propone la remediación (precio en ARS, línea indexada por inflación), pero no la aprueba: queda
  para una persona. En CO el APR supera el tope de la tasa efectiva: `RATE_ABOVE_CAP`. CL y PE no tienen emisión local:
  Global Card en USD con liquidación USDC."
- Extra: `playbooks/resolved/scenarios/ar_devaluation_shock.md` (la línea en ARS salta 30%).
- Por qué importa: un mercado nuevo es configuración validada (hypothesis prueba que ningún programa supera un tope),
  no código.

## 2. Presentación tardía que se resuelve sola (40 s)
- Con `uv run python -c "…"` o desde la consola, mostrá una transacción con historial
  `AUTHORIZED → EXPIRED_AUTH → RESOLVED_LATE_ARRIVAL → SETTLED`.
- Decí: "La conciliación es una función pura de silver y de la fecha de corte. El día 5 la autorización figura sin
  presentación (`MISSING_PRESENTMENT` abierta). Cuando llega el archivo tardío, la misma lógica la cierra. No hay estado
  mutable que arreglar a mano."
- Dato: el lead time de excepción a resolución está en la pestaña ROI (≈2.6 días).

## 3. Excepción monetaria frenada en `pendiente_humano` (40 s)
- Abrí el tablero → pestaña Agentes → "Cola de pendiente_humano" (ordenada por monto en riesgo).
- Decí: "Balanza detecta y redacta, nunca ejecuta. Toda excepción monetaria, incluso la explicada por propina o FX,
  queda como propuesta. Si un agente intenta aprobarla, el ledger lo rechaza (`PermissionError`)."
- Probalo en vivo: elegí una propuesta y aprobala con un nombre de persona.

## 4. Bloqueo de tarjeta desde la consola que llega al lake (40 s)
![Consola](img/consola.png)

- En la consola, buscá `U000010` → tarjeta `C000010` → bloqueala con motivo y operador.
- La API (`GET /cards/C000010`) la muestra bloqueada en la consulta siguiente (`status_source: ops`).
- Corré `make replay DAY=2026-12-19`: silver la refleja y la fuente vuelve a ser `silver`. La auditoría guarda quién,
  cuándo y por qué.
- Decí: "La consola no escribe en la base: emite un `ops_event` con contrato v1 que entra por la misma ingesta. El Juez
  (V4) vuelve a ejecutar todo con esas entradas de operador y da el mismo hash."

## 5. Impacto de un cambio de columna (30 s)
![Catálogo](img/catalogo.png)

- `make impact COL=silver.transactions.final_billing_amount_minor` → 16 activos del catálogo: gold, métricas, tableros
  y los dueños a avisar.
- `make impact COL=silver.transactions.amount_minor` → la columna no existe; sugiere las parecidas.
- El mismo linaje está en OpenMetadata: 70 tablas, 105 aristas, 7 métricas, glosario y dominios cargados por REST.
- Decí: "Una sola definición de *cliente activo* (macro → `dim_customer`); un test falla si otro modelo la calcula."

## 6. Tablero de agentes (40 s)
![Agentes](img/tablero_agentes.png)
![ROI](img/tablero_roi.png)

- Tarjetas: trabajando, ocioso, dormido, bloqueado o caído, con una regla explícita y testeada.
- PASS del Juez al primer intento, timeline y costo por tarea: 0 en modo reglas; el gateway registraría tokens del
  modelo y USD.
- Antes y después sobre los mismos datos: la detección es igual; las propuestas, los resúmenes y las verificaciones
  solo existen con agentes.
- Decí: "ROI sin 'horas ahorradas': tareas, lead time, retrabajo, costo y precisión y recall, todo de logs."

## 7. Juez: PASS y un FAIL provocado (50 s)
- `runs/verify/latest.md`: V1 spec ↔ tests, V2 la plata cierra, V3 cero PAN y PII, V4 mismo hash al volver a ejecutar,
  V5 precisión y recall 1.0 en los 12 tipos de anomalía, V6 lo que los agentes dicen que hicieron existe, G1 y G2
  gobierno.
- `runs/verify/demo_fail_provocado.md`: la demo borra las excepciones de faltante de liquidación en una copia → V2 da
  FAIL con el lote exacto.
- Contá un caso real: el Juez encontró bugs genuinos durante la construcción (estado USDC pisado por un faltante fiat,
  sumas que DuckDB exportaba como `double`, evidencia de un agente que cambiaba de hash, PAN duplicados con 50000
  tarjetas). Ver `docs/DECISIONES.md`.

## Si preguntan "¿en qué es malo?"
Ver `docs/ESTADO.md` → "Qué salió mal" y "Qué haría distinto".
