"""Generate SDK reading values from the platform's TypeSpec OpenAPI output.

Usage: python scripts/generate_reading_types.py /path/to/contracts/dist/openapi.json
Only schemas reachable from reading and document extraction operations are emitted.
"""

import argparse
import json
import keyword
import re
from pathlib import Path


def generate(spec: dict) -> str:
    schemas = dict(spec["components"]["schemas"])
    reached: set[str] = set()

    def visit(value: object) -> None:
        if isinstance(value, dict):
            if "$ref" in value:
                name = value["$ref"].rsplit("/", 1)[-1]
                if name not in reached:
                    reached.add(name)
                    visit(schemas[name])
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    for path, methods in spec["paths"].items():
        for operation in methods.values():
            if operation.get("operationId", "").split("_")[0] in {"ReadingOperations", "DocumentExtractionOperations"}:
                body = operation.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema", {})
                if "$ref" in body:
                    name = body["$ref"].rsplit("/", 1)[-1]
                    schema = schemas[name]
                    path_fields = set(re.findall(r"\{([^{}]+)\}", path))
                    if path_fields.intersection(schema.get("properties", {})):
                        body_name = f"{name}Body"
                        schemas[body_name] = {
                            **schema,
                            "properties": {key: value for key, value in schema["properties"].items() if key not in path_fields},
                            "required": [key for key in schema.get("required", []) if key not in path_fields],
                        }
                        body = {"$ref": f"#/components/schemas/{body_name}"}
                visit(body)
                visit(operation.get("responses", {}))

    def annotation(schema: dict) -> str:
        if "$ref" in schema:
            return schema["$ref"].rsplit("/", 1)[-1]
        variants = schema.get("anyOf", schema.get("oneOf"))
        if variants:
            return "Union[" + ", ".join(annotation(item) for item in variants) + "]"
        if "enum" in schema or "const" in schema:
            values = schema.get("enum", [schema.get("const")])
            return "Literal[" + ", ".join(repr(value) for value in values) + "]"
        kind = schema.get("type")
        if kind == "array":
            if "prefixItems" in schema:
                return "tuple[" + ", ".join(annotation(item) for item in schema["prefixItems"]) + "]"
            return f"list[{annotation(schema.get('items', {}))}]"
        if kind == "object":
            extra = schema.get("additionalProperties", {})
            return f"dict[str, {annotation(extra) if isinstance(extra, dict) else 'Any'}]"
        return {"string": "str", "integer": "int", "number": "float", "boolean": "bool", "null": "None"}.get(kind, "Any")

    lines = ['"""Generated from contracts/src via generate_reading_types.py. Do not edit."""', "", "from __future__ import annotations", "", "from typing import Any, Literal, TypedDict, Union", ""]
    objects = {name for name in reached if "properties" in schemas[name]}
    for name in sorted(objects):
        schema = schemas[name]
        required = set(schema.get("required", [])) - {key for key, value in schema["properties"].items() if "default" in value}
        properties = schema["properties"]
        for base, fields, parent, total in [
            (f"_{name}Required", {k: v for k, v in properties.items() if k in required}, "TypedDict", True),
            (name, {k: v for k, v in properties.items() if k not in required}, f"_{name}Required", False),
        ]:
            if any(keyword.iskeyword(key) or not key.isidentifier() for key in fields):
                # A wire field named `from` cannot be spelled in class syntax.
                mapping = ", ".join(f"{key!r}: {annotation(value)!r}" for key, value in fields.items())
                if total:
                    lines += ["", f"{base} = TypedDict({base!r}, {{{mapping}}})"]
                else:
                    extra = f"_{name}Optional"
                    lines += ["", f"{extra} = TypedDict({extra!r}, {{{mapping}}}, total=False)", "", f"class {base}({parent}, {extra}):", "    pass"]
            else:
                suffix = "" if total else ", total=False"
                lines += ["", f"class {base}({parent}{suffix}):"]
                lines += [f"    {key}: {annotation(value)}" for key, value in fields.items()] or ["    pass"]


    emitted = set(objects)

    def emit_alias(name: str) -> None:
        if name in emitted:
            return
        emitted.add(name)
        value = schemas[name]
        for reference in re.findall(r'"\$ref": "#/components/schemas/([^\"]+)"', json.dumps(value)):
            emit_alias(reference)
        lines.extend(["", f"{name} = {annotation(value)}"])

    for name in sorted(reached - objects):
        emit_alias(name)
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schema", type=Path)
    args = parser.parse_args()
    output = Path(__file__).resolve().parents[1] / "rootcause" / "_reading_types.py"
    output.write_text(generate(json.loads(args.schema.read_text())))
    print(f"Generated {output.name}")
