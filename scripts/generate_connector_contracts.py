"""Generate SDK connector wire types from the platform's emitted TypeSpec schemas."""

import argparse
import json
from pathlib import Path

ROOTS = [
    "ConnectorHealth", "ConnectorBrowsePage", "ConnectorRelation", "ConnectorPreview",
    "ConnectorEstimate", "ConnectorMount", "ConnectorUnmounted", "ConnectorRun",
    "MountedFileCopy", "ConnectorSelection", "MaterialiseMode", "WriteMode",
    "PublicMoveCommand", "MoveCommandResult", "UnlinkCommandResult", "PublicShareResult", "PublicShareCommand",
    "OrderingColumnChoice", "SetOrderingColumnsResult", "ApiCatalog",
    "SourceCatalogPage", "SourceCatalogView", "ConnectorRegistrationRequest", "ConnectorRegistered", "ConnectorCredentialFlow",
]


def generate(schemas: dict, roots: list[str] = ROOTS) -> str:
    """Emit the reachable definitions in dependency order, without runtime imports."""
    emitted: dict[str, str] = {}
    pending: set[str] = set()

    def annotation(schema: dict) -> str:
        if "$ref" in schema:
            name = schema["$ref"].rsplit("/", 1)[-1]
            visit(name)
            return name
        if "const" in schema:
            return f"Literal[{schema['const']!r}]"
        if "enum" in schema:
            return "Literal[" + ", ".join(repr(v) for v in schema["enum"]) + "]"
        if "anyOf" in schema or "oneOf" in schema:
            return " | ".join(dict.fromkeys(annotation(v) for v in schema.get("anyOf", schema.get("oneOf"))))
        kind = schema.get("type")
        if isinstance(kind, list):
            return " | ".join(annotation({**schema, "type": item}) for item in kind)
        if kind == "array":
            return f"list[{annotation(schema.get('items', {}))}]"
        if kind == "object":
            values = schema.get("additionalProperties", schema.get("unevaluatedProperties", {}))
            return f"dict[str, {annotation(values) if isinstance(values, dict) else 'Any'}]"
        return {"string": "str", "integer": "int", "number": "float", "boolean": "bool", "null": "None"}.get(kind, "Any")

    def object_fields(schema: dict) -> tuple[dict, set[str]]:
        properties, required = {}, set()
        for parent in schema.get("allOf", []):
            inherited = schemas[parent["$ref"].rsplit("/", 1)[-1]] if "$ref" in parent else parent
            fields, needed = object_fields(inherited)
            properties.update(fields)
            required.update(needed)
        properties.update(schema.get("properties", {}))
        required.update(schema.get("required", []))
        return properties, required

    def visit(name: str) -> None:
        if name in emitted or name in pending:
            return
        pending.add(name)
        schema = schemas[name]
        if "properties" in schema or "allOf" in schema:
            properties, required = object_fields(schema)
            fields = [(key, annotation(value)) for key, value in properties.items()]
            mandatory = [f"    {key}: {value}" for key, value in fields if key in required]
            optional = [f"    {key}: {value}" for key, value in fields if key not in required]
            base = f"_{name}Required" if optional and mandatory else name
            text = f"class {base}(TypedDict{', total=False' if not mandatory else ''}):\n" + "\n".join(mandatory or optional or ["    pass"])
            if optional and mandatory:
                text += f"\n\nclass {name}({base}, total=False):\n" + "\n".join(optional)
            emitted[name] = text
        else:
            emitted[name] = f"{name} = {annotation(schema)}"
        pending.remove(name)

    for name in roots:
        visit(name)
    return '\n'.join([
        '# Generated from contracts/src by scripts/generate_connector_contracts.py. Do not edit.',
        '"""Connector and source command wire types, owned by the platform TypeSpec contracts."""',
        'from __future__ import annotations',
        'from typing import Any, Literal, TypedDict',
        '', '\n\n'.join(emitted.values()), '',
    ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schema", type=Path, help="Platform contracts/dist/openapi.json")
    args = parser.parse_args()
    output = Path(__file__).resolve().parents[1] / "rootcause" / "connector_contracts.py"
    output.write_text(generate(json.loads(args.schema.read_text())["components"]["schemas"]))
