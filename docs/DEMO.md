# Demo de 5 minutos

Datos, cliente (QuickBite) y parámetros de mercado **sintéticos**. Antes: `make demo` (≈4 min, deja todo levantado).
Servicios: tablero `http://127.0.0.1:8501` · consola `http://127.0.0.1:8502` · API `http://127.0.0.1:8600/docs` ·
catálogo `state/catalog/index.html` (y OpenMetadata en `http://gilbert:8585`). Capturas en `docs/img/`.

## 1. Playbook de QuickBite en AR con conflicto (40 s)
![Negocio](img/tablero_negocio.png)

- Mostrar `playbooks/resolved/conflicts.json` → `QuickBite_AR`.
- Decir: "QuickBite quiere precios en USD; AR tiene control cambiario → `FX_PRICING_IN_CONTROLLED_MARKET` **block**.
  El resolvedor propone la remediación (precio en ARS, línea indexada por inflación), pero no la aprueba: queda para
  un humano. En CO el APR supera el tope de la tasa efectiva → `RATE_ABOVE_CAP`. CL y PE no tienen emisión local →
  Global Card en USD con liquidación USDC."
- Extra: `playbooks/resolved/scenarios/ar_devaluation_shock.md` (la línea en ARS salta 30%).
- Por qué importa: un mercado nuevo es configuración validada (hypothesis prueba que nunca se supera un tope), no código.

## 2. Presentación tardía que se resuelve sola (40 s)
- `uv run python -c "…"` o consola → una transacción con historial
  `AUTHORIZED → EXPIRED_AUTH → RESOLVED_LATE_ARRIVAL → SETTLED`.
- Decir: "La conciliación es una función pura de silver y la fecha de corte. El día 5 la autorización figura sin
  presentación (`MISSING_PRESENTMENT` abierta); cuando llega el archivo tardío, la misma lógica la cierra. No hay
  estado mutable que arreglar a mano."
- Dato: lead time excepción → resolución en la pestaña ROI (≈2,6 días).

## 3. Excepción de plata frenada en `pendiente_humano` (40 s)
- Tablero → pestaña Agentes → "Cola de pendiente_humano" (ordenada por monto en riesgo).
- Decir: "Balanza detecta y redacta, nunca ejecuta. Toda diferencia de plata, incluso la explicada por propina o FX,
  queda como propuesta. Si un agente intenta aprobarla, el ledger lo rechaza (`PermissionError`)."
- Probar en vivo: elegir una propuesta y aprobarla con nombre humano.

## 4. Bloqueo desde la consola que llega al lake (40 s)
![Consola](img/consola.png)

- Consola → buscar `U000010` → tarjeta `C000010` → bloquear con motivo y operador.
- La API (`GET /cards/C000010`) la muestra bloqueada al instante (`status_source: ops`).
- `make replay DAY=2026-12-19` → silver la refleja y la fuente vuelve a ser `silver`. Auditoría: quién, cuándo, por qué.
- Decir: "La consola no escribe en la base: emite un `ops_event` con contrato v1 que entra por la misma ingesta. El
  Juez (V4) re-ejecuta todo con esas entradas de operador y da el mismo hash."

## 5. Impacto de un cambio de columna (30 s)
![Catálogo](img/catalogo.png)

- `make impact COL=silver.transactions.final_billing_amount_minor` → 16 activos: gold, métricas, tableros, owners a
  avisar.
- `make impact COL=silver.transactions.amount_minor` → no existe, sugiere las parecidas.
- Mismo linaje en OpenMetadata (70 tablas, 105 aristas, 7 métricas, glosario y dominios cargados por REST).
- Decir: "Una sola definición de *cliente activo* (macro → `dim_customer`); un test falla si otro modelo la calcula."

## 6. Tablero de agentes (40 s)
![Agentes](img/tablero_agentes.png)
![ROI](img/tablero_roi.png)

- Tarjetas: trabajando / ocioso / dormido / bloqueado / caído con regla explícita y testeada.
- PASS del Juez al primer intento, timeline, costo por tarea (0 en modo reglas; el gateway registraría tokens y USD).
- Antes/después sobre los mismos datos: detección igual; propuestas, resúmenes y verificaciones solo con agentes.
- Decir: "ROI sin 'horas ahorradas': tareas, lead time, retrabajo, costo y precisión/recall, todo de logs."

## 7. Verificador: PASS y un FAIL provocado (50 s)
- `runs/verify/latest.md`: V1 spec↔tests, V2 la plata cierra, V3 cero PAN/PII, V4 mismo hash re-ejecutando,
  V5 precisión/recall 1,0 en los 12 tipos de anomalía, V6 lo que los agentes dicen que hicieron existe, G1/G2 gobierno.
- `runs/verify/demo_fail_provocado.md`: se borran excepciones de faltante de liquidación en una copia → V2 FAIL con el
  lote exacto.
- Contar un caso real: el Juez encontró bugs genuinos durante la construcción (estado USDC pisado por un faltante
  fiat, sumas que DuckDB exportaba como `double`, evidencia de un agente que cambiaba de hash, PAN duplicados a 50k).
  Ver `docs/DECISIONES.md`.

## Si preguntan "¿en qué es malo?"
Ver `docs/ESTADO.md` → "Qué salió mal / qué haría distinto".
