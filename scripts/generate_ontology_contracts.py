"""Generate SDK wire types from the platform's compiled TypeSpec schema.

Usage: python scripts/generate_ontology_contracts.py /path/to/contracts/dist/openapi.json
"""

import argparse
import json
import keyword
import re
from pathlib import Path


ROOTS = [
    "PublicOntologyCommand", "ApplyResult", "OntologyCatalogPage", "OntologyGraph", "ConceptDetail",
    "PublicOntologyCatalogFilters", "PublicLibraryList", "PublicLibraryPreview", "PublicLibraryAttached",
    "TableFactsView", "FactName", "PublicLocationEnrichment", "PublicGeocodeRequest", "PublicGeocodeResult",
]


def generate(schemas: dict) -> str:
    """Emit only schema definitions reachable from the SDK's ontology methods."""
    reached: set[str] = set()
    definitions: dict[str, str] = {}

    def identifier(name: str) -> str:
        value = re.sub(r"\W", "_", name)
        return value + "_" if keyword.iskeyword(value) else value

    def annotation(schema: dict, owner: str) -> str:
        if "$ref" in schema:
            name = schema["$ref"].rsplit("/", 1)[-1]
            visit(name)
            return repr(identifier(name))
        if "const" in schema:
            return f"Literal[{schema['const']!r}]"
        if "enum" in schema:
            return "Literal[" + ", ".join(repr(value) for value in schema["enum"]) + "]"
        choices = schema.get("anyOf", schema.get("oneOf"))
        if choices:
            return "Union[" + ", ".join(annotation(choice, owner) for choice in choices) + "]"
        kind = schema.get("type")
        if isinstance(kind, list):
            return "Union[" + ", ".join(annotation({**schema, "type": value}, owner) for value in kind) + "]"
        if kind == "array":
            return f"list[{annotation(schema.get('items', {}), owner + 'Item')}]"
        if "properties" in schema or "allOf" in schema:
            if owner not in schemas:
                schemas[owner] = schema
                visit(owner)
            return repr(identifier(owner))
        if kind == "object":
            additional = schema.get("additionalProperties")
            return f"dict[str, {annotation(additional, owner + 'Value') if isinstance(additional, dict) else 'Any'}]"
        return {"string": "str", "integer": "int", "number": "float", "boolean": "bool", "null": "None"}.get(kind, "Any")

    def fields(schema: dict) -> tuple[dict, set]:
        properties = dict(schema.get("properties", {}))
        required = set(schema.get("required", []))
        for base in schema.get("allOf", []):
            inherited, needs = fields(schemas[base["$ref"].rsplit("/", 1)[-1]] if "$ref" in base else base)
            properties = {**inherited, **properties}
            required |= needs
        return properties, required

    def visit(name: str) -> None:
        if name in reached:
            return
        reached.add(name)
        schema = schemas[name]
        pyname = identifier(name)
        if "properties" in schema or "allOf" in schema:
            properties, required = fields(schema)
            members = []
            for field, value in properties.items():
                kind = annotation(value, name + "_" + field)
                members.append(f"    {field!r}: {kind if field in required else f'NotRequired[{kind}]'},")
            definitions[name] = f"{pyname} = TypedDict({pyname!r}, {{\n" + "\n".join(members) + "\n})"
        else:
            definitions[name] = f"{pyname} = {annotation(schema, name)}"

    for name in ROOTS:
        visit(name)
    return '\n'.join([
        '# Generated from contracts/src through contracts/dist/openapi.json. Do not edit.',
        '"""Ontology wire types; regenerate with scripts/generate_ontology_contracts.py."""',
        'from typing import Any, Literal, TypedDict, Union',
        'from typing_extensions import NotRequired',
        '', *[definitions[name] + '\n' for name in sorted(definitions)],
    ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    arguments = parser.parse_args()
    schemas = json.loads(arguments.spec.read_text())["components"]["schemas"]
    target = Path(__file__).resolve().parents[1] / "rootcause" / "_ontology_contracts.py"
    target.write_text(generate(schemas))
    print(f"Wrote {target.name}")
