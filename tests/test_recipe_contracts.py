"""Generated public types must not expose an operation's internal request."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from generate_recipe_contracts import generate


def test_public_body_replaces_internal_body_and_retains_required_fields():
    spec = {
        "components": {"schemas": {
            "Internal": {"type": "object", "properties": {"organisationId": {"type": "string"}}},
            "Public": {"type": "object", "required": ["name"], "properties": {"name": {"type": "string"}, "description": {"type": "string"}}},
            "Operation": {"type": "string"},
        }},
        "paths": {"/api/v1/recipes": {"post": {
            "operationId": "RecipeOperations_create", "x-rc-public-body": "Public",
            "x-rc-access": "write", "x-rc-scopes": ["datasets:write"],
            "requestBody": {"content": {"application/json": {"schema": {"$ref": "#/components/schemas/Internal"}}}},
        }}},
    }
    types, permissions = generate(spec)
    assert "organisationId" not in types
    assert "'name': str" in types
    assert "'description': NotRequired[str]" in types
    assert json.loads(permissions)["POST /api/v1/recipes"]["access"] == "write"
