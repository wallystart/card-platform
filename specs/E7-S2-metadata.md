# E7-S2 Carga de metadata

## Por qué
"Tres definiciones de cliente activo" y "miedo a cambiar esquemas" se resuelven con metadata completa y linaje.

## Qué
- Dominios, dueños (los agentes y Julian), descripciones, glosario y tags (PII, tokenizado, financiero).
- Linaje desde el manifiesto de dbt y la ingesta: landing → bronze → silver → gold → métricas → tableros.
- Carga a OpenMetadata por REST.

## Criterios
- **AC-1** Dado el catálogo, cuando reviso los activos del catálogo en gold, entonces todos tienen dueño, descripción,
  término de glosario y linaje hasta landing.
- **AC-2** Dado el catálogo, cuando reviso dominios, glosario y tags, entonces están los cinco dominios (Transacciones,
  Fraude, Lending, Operaciones, Conciliación), los términos cliente activo, presentación, liquidación, conciliado, monto
  en riesgo y CFT/APR, y el PAN de la red marcado como PII.
- **AC-3** Dado OpenMetadata, cuando cargo el catálogo, entonces no hay errores y los activos del catálogo en gold
  también cumplen AC-1 allá. El test se saltea sin acceso a Gilbert.

## Fuera de alcance
- Linaje a nivel columna dentro de OpenMetadata (el análisis de impacto lo resuelve localmente).
