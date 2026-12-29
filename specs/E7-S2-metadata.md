# E7-S2 Carga de metadata

## Por qué
"Tres definiciones de cliente activo" y "miedo a cambiar schemas" se resuelven con metadata completa y linaje.

## Qué
- Dominios, owners (agentes + Julian), descripciones, glosario, tags (PII, tokenizado, financiero), linaje desde el
  manifiesto de dbt + ingesta (landing → bronze → silver → gold → métricas → tableros). Carga a OpenMetadata por REST.

## Criterios
- **AC-1** Dado el catálogo, cuando reviso los activos gold, entonces todos tienen owner, descripción, término de glosario
  y linaje hasta landing.
- **AC-2** Dado el catálogo, cuando reviso dominios, glosario y tags, entonces están los cinco dominios, los términos
  pedidos y el PAN de la red marcado como PII.
- **AC-3** Dado OpenMetadata, cuando cargo el catálogo, entonces no hay errores y los gold allá también cumplen AC-1 (se
  saltea sin acceso a Gilbert).

## Fuera de alcance
- Linaje a nivel columna dentro de OpenMetadata (el análisis de impacto lo resuelve localmente).
