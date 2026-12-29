# E7-S4 MCP del catálogo

## Por qué
Los agentes y Claude Code operan el catálogo en lenguaje natural, como con el servidor Model Context Protocol (MCP) de
OpenMetadata.

## Qué
- Servidor MCP mínimo propio (stdio) con `buscar_activo`, `impacto_de_cambio` y `definicion_de_metrica`; `.mcp.json`.
- Brújula lo usa en el resumen diario. OpenMetadata 2.1 trae el suyo en `/mcp` (documentado).

## Criterios
- **AC-1** Dado el servidor por stdio, cuando hago initialize, tools/list y tools/call de las tres herramientas, entonces
  responde JSON-RPC válido con resultados.

## Fuera de alcance
- Transporte HTTP/SSE del servidor propio.
