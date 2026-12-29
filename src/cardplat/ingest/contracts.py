"""Contratos versionados: validación JSON Schema, registro y esquema Arrow derivado del contrato."""

from __future__ import annotations

import json
from functools import cache

import pyarrow as pa
import yaml
from jsonschema import Draft202012Validator

from cardplat.core.paths import REPO

CONTRACTS = REPO / "contracts"
OPS_TYPES = {"card_blocked", "card_unblocked", "manual_adjustment"}


@cache
def registry() -> dict:
    return yaml.safe_load((CONTRACTS / "registry.yaml").read_text())


def contract_for(event_type: str) -> str:
    return "ops_event" if event_type in OPS_TYPES else event_type


@cache
def schema(kind: str, name: str, version: str) -> dict:
    return json.loads((CONTRACTS / kind / name / f"{version}.json").read_text())


@cache
def validator(kind: str, name: str, version: str) -> Draft202012Validator:
    return Draft202012Validator(schema(kind, name, version))


def version_info(kind: str, name: str, version: str) -> dict | None:
    return registry()[kind].get(name, {}).get("versions", {}).get(version)


def errors(kind: str, name: str, version: str, record: dict) -> list[str]:
    return [
        f"{'/'.join(map(str, e.path)) or '<raíz>'}: {e.message}"
        for e in validator(kind, name, version).iter_errors(record)
    ]


def _arrow_type(prop: dict) -> pa.DataType:
    t = prop.get("type")
    if isinstance(t, list):
        t = next(x for x in t if x != "null")
    if t is None:  # const / enum
        v = prop.get("const", (prop.get("enum") or [""])[0])
        t = {bool: "boolean", int: "integer", float: "number"}.get(type(v), "string")
    return {"string": pa.string(), "integer": pa.int64(), "number": pa.float64(), "boolean": pa.bool_()}[t]


def arrow_schema(kind: str, name: str, versions: list[str] | None = None, drop=(), extra=()) -> pa.Schema:
    """Unión de campos de las versiones aceptadas (los opcionales nuevos quedan nulos en filas viejas)."""
    versions = versions or [v for v, i in registry()[kind][name]["versions"].items() if i["accepted"]]
    fields: dict[str, pa.DataType] = {}
    for v in versions:
        for k, p in schema(kind, name, v)["properties"].items():
            if k not in drop:
                fields.setdefault(k, _arrow_type(p))
    for k, t in extra:
        fields[k] = t
    return pa.schema(list(fields.items()))
