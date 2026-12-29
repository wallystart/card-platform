"""Servidor MCP mínimo (stdio, JSON-RPC 2.0) sobre el catálogo propio (E7-S4). Tres herramientas:
buscar_activo, impacto_de_cambio, definicion_de_metrica. Lo usan Mapa y Brújula (y cualquier cliente MCP).
Config de ejemplo en .mcp.json. OpenMetadata 2.1 trae su propio MCP en /mcp (ver docs/GILBERT.md)."""

from __future__ import annotations

import json
import os
import sys

from cardplat.catalog.build import build_catalog, impact
from cardplat.core.paths import get_paths
from cardplat.metrics.confidence import metric_values

PROTOCOL = "2025-06-18"
TOOLS = [
    {
        "name": "buscar_activo",
        "description": "Busca activos del catálogo (tablas, métricas, tableros) por texto en nombre, "
        "descripción, dominio, owner o término de glosario.",
        "inputSchema": {"type": "object", "properties": {"texto": {"type": "string"}}, "required": ["texto"]},
    },
    {
        "name": "impacto_de_cambio",
        "description": "Si cambio esta columna (capa.tabla.columna), ¿qué modelos, métricas y "
        "tableros rompo y a qué owners aviso?",
        "inputSchema": {
            "type": "object",
            "properties": {"columna": {"type": "string"}},
            "required": ["columna"],
        },
    },
    {
        "name": "definicion_de_metrica",
        "description": "Definición de negocio, SQL, owner, valor actual y confianza "
        "calculada de una métrica del diccionario.",
        "inputSchema": {
            "type": "object",
            "properties": {"nombre": {"type": "string"}},
            "required": ["nombre"],
        },
    },
]


class Server:
    def __init__(self, home: str | None = None):
        self.paths = get_paths(home or os.environ.get("CARDPLAT_HOME"))
        p = self.paths.state / "catalog" / "catalog.json"
        self.cat = json.loads(p.read_text()) if p.exists() else build_catalog(self.paths)

    def buscar_activo(self, texto: str) -> list[dict]:
        t = texto.lower()
        out = []
        for a in self.cat["assets"]:
            hay = " ".join(
                [a["fqn"], a["description"] or "", a["domain"] or "", a["owner"] or "", *a["glossary_terms"]]
            ).lower()
            if t in hay:
                out.append(
                    {
                        k: a[k]
                        for k in (
                            "fqn",
                            "layer",
                            "owner",
                            "domain",
                            "description",
                            "glossary_terms",
                            "tags",
                            "lineage_to_landing",
                        )
                    }
                )
        return out[:25]

    def impacto_de_cambio(self, columna: str) -> dict:
        return impact(self.paths, columna)

    def definicion_de_metrica(self, nombre: str) -> dict:
        for m in metric_values(self.paths):
            if m["name"] == nombre or m["label"].lower() == nombre.lower():
                return m
        return {
            "error": f"métrica desconocida: {nombre}",
            "disponibles": [m["name"] for m in metric_values(self.paths)],
        }

    def handle(self, msg: dict) -> dict | None:
        mid, method, params = msg.get("id"), msg.get("method"), msg.get("params") or {}
        if mid is None:  # notificación (p. ej. notifications/initialized)
            return None
        try:
            if method == "initialize":
                res = {
                    "protocolVersion": PROTOCOL,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "cardplat-catalogo", "version": "1.0.0"},
                }
            elif method == "tools/list":
                res = {"tools": TOOLS}
            elif method == "tools/call":
                name, args = params["name"], params.get("arguments") or {}
                if name not in {t["name"] for t in TOOLS}:
                    raise KeyError(name)
                data = getattr(self, name)(**args)
                res = {
                    "content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False, default=str)}],
                    "isError": isinstance(data, dict) and "error" in data,
                }
            elif method == "ping":
                res = {}
            else:
                return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"método {method}"}}
            return {"jsonrpc": "2.0", "id": mid, "result": res}
        except Exception as e:  # noqa: BLE001
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32603, "message": repr(e)}}


def main() -> int:
    srv = Server()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        resp = srv.handle(json.loads(line))
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
