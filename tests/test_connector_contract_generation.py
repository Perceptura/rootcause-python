"""Generated wire types keep inherited fields and typed maps in TypeSpec."""

from scripts.generate_connector_contracts import generate


def test_inherited_fields_and_typed_parameter_maps():
    schemas = {
        "Base": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]},
        "Entry": {"type": "object", "allOf": [{"$ref": "#/components/schemas/Base"}], "properties": {
            "kind": {"type": "string", "enum": ["source"]},
            "parameters": {"type": "object", "unevaluatedProperties": {"type": "string"}},
        }, "required": ["kind"]},
    }
    result = generate(schemas, roots=["Entry"])
    assert "id: str" in result
    assert "kind: Literal['source']" in result
    assert "parameters: dict[str, str]" in result
    assert "class Entry(_EntryRequired, total=False)" in result
