"""Generate recipe wire types and access metadata from the platform's TypeSpec output.

Run after npm run contracts in the platform checkout:
    python scripts/generate_recipe_contracts.py /path/to/platform/contracts/dist/openapi.json
"""

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def generate(spec: dict) -> tuple[str, str]:
    schemas = spec["components"]["schemas"]
    reached: set[str] = set()

    def annotation(schema: dict) -> str:
        if "$ref" in schema:
            name = schema["$ref"].rsplit("/", 1)[-1]
            reached.add(name)
            return repr(name)
        variants = schema.get("anyOf", schema.get("oneOf"))
        if variants is not None:
            return "Union[" + ", ".join(annotation(item) for item in variants) + "]"
        if "enum" in schema:
            return "Literal[" + ", ".join(repr(item) for item in schema["enum"]) + "]"
        if "const" in schema:
            return f"Literal[{schema['const']!r}]"
        kind = schema.get("type")
        if kind == "array" and "prefixItems" in schema:
            return "tuple[" + ", ".join(annotation(item) for item in schema["prefixItems"]) + "]"
        if kind == "array":
            return f"list[{annotation(schema.get('items', {}))}]"
        if kind == "object" or "additionalProperties" in schema:
            additional = schema.get("additionalProperties")
            return f"dict[str, {annotation(additional) if isinstance(additional, dict) else 'Any'}]"
        return {"string": "str", "integer": "int", "number": "float", "boolean": "bool", "null": "None"}.get(kind, "Any")

    def fields(schema: dict) -> tuple[dict, set[str]]:
        properties = dict(schema.get("properties", {}))
        required = set(schema.get("required", []))
        for parent in schema.get("allOf", []):
            inherited = schemas[parent["$ref"].rsplit("/", 1)[-1]] if "$ref" in parent else parent
            more, needed = fields(inherited)
            properties.update(more)
            required.update(needed)
        return properties, required

    operations = {}
    for path, methods in spec["paths"].items():
        for method, operation in methods.items():
            if not isinstance(operation, dict) or not operation.get("operationId", "").startswith(("RecipeOperations_", "TableOperations_")):
                continue
            if operation.get("x-rc-unpublished"):
                continue
            if not operation.get("x-rc-scopes") or not operation.get("x-rc-access"):
                raise ValueError(f"Unclassified public operation: {method} {path}")
            operations[f"{method.upper()} {path}"] = {
                "access": operation["x-rc-access"], "scopes": operation["x-rc-scopes"],
            }
            request = operation.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema")
            if operation.get("x-rc-public-body"):
                request = {"$ref": "#/components/schemas/" + operation["x-rc-public-body"]}
            if request:
                annotation(request)
                if "$ref" in request:
                    model = request["$ref"].rsplit("/", 1)[-1]
                    properties, required = fields(schemas[model])
                    path_parameters = {parameter["name"] for parameter in operation.get("parameters", []) if parameter.get("in") == "path"}
                    if path_parameters:
                        name = model + "Body"
                        schemas[name] = {"type": "object", "properties": {key: value for key, value in properties.items() if key not in path_parameters}, "required": sorted(required - path_parameters)}
                        reached.add(name)
            for response in operation.get("responses", {}).values():
                for content in response.get("content", {}).values():
                    if "schema" in content:
                        annotation(content["schema"])
    reached.add("Operation")
    emitted = {}
    while reached - emitted.keys():
        name = sorted(reached - emitted.keys())[0]
        schema = schemas[name]
        properties, required = fields(schema)
        if properties:
            members = []
            for key, value in properties.items():
                type_name = annotation(value)
                if key not in required:
                    type_name = f"NotRequired[{type_name}]"
                members.append(f"    {key!r}: {type_name},")
            emitted[name] = f"{name} = TypedDict({name!r}, {{\n" + "\n".join(members) + "\n})"
        else:
            emitted[name] = f"{name} = {annotation(schema)}"
    header = '# Generated from contracts/src through TypeSpec OpenAPI. Do not edit.\nfrom typing import Any, Literal, Union\nfrom typing_extensions import NotRequired, TypedDict\n\n'
    return header + "\n\n".join(emitted[name] for name in sorted(emitted)) + "\n", json.dumps(operations, indent=2, sort_keys=True) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    args = parser.parse_args()
    types, operations = generate(json.loads(args.spec.read_text()))
    (ROOT / "rootcause" / "_recipe_contracts.py").write_text(types)
    (ROOT / "rootcause" / "sandbox" / "recipe_operations.json").write_text(operations)


if __name__ == "__main__":
    main()
