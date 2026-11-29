"""TypeSpec values remain valid Python, including reserved wire names and defaulted inputs."""

import ast
import importlib.util
from copy import deepcopy
from pathlib import Path


def test_reserved_fields_and_defaults_generate_valid_typed_dicts():
    spec = importlib.util.spec_from_file_location("reading_type_generator", Path(__file__).parents[1] / "scripts/generate_reading_types.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    schema = {"components": {"schemas": {"Column": {"type": "object", "required": ["from", "trim"], "properties": {"from": {"type": "string"}, "trim": {"type": "boolean", "default": True}}}}}, "paths": {"/detect": {"post": {"operationId": "ReadingOperations_detect", "responses": {"200": {"$ref": "#/components/schemas/Column"}}}}}}
    result = module.generate(schema)
    ast.parse(result)
    namespace = {}
    exec(result, namespace)  # noqa: S102 - runs the generated module
    assert namespace["Column"].__required_keys__ == {"from"}
    assert namespace["Column"].__optional_keys__ == {"trim"}


def test_public_request_body_omits_path_fields_without_changing_the_response():
    spec = importlib.util.spec_from_file_location("reading_type_generator", Path(__file__).parents[1] / "scripts/generate_reading_types.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    reference = {"$ref": "#/components/schemas/ExtractionRequest"}
    schema = {
        "components": {
            "schemas": {
                "ExtractionRequest": {
                    "type": "object",
                    "required": ["wsId", "datasetIds", "preview"],
                    "properties": {
                        "wsId": {"type": "string"},
                        "datasetIds": {"type": "array", "items": {"type": "string"}},
                        "preview": {"type": "boolean", "default": False},
                    },
                },
            },
        },
        "paths": {
            "/workspaces/{wsId}/extract": {
                "post": {
                    "operationId": "DocumentExtractionOperations_extract",
                    "parameters": [{"in": "path", "name": "wsId"}],
                    "requestBody": {"content": {"application/json": {"schema": reference}}},
                    "responses": {"200": {"content": {"application/json": {"schema": reference}}}},
                },
            },
        },
    }
    original = deepcopy(schema)
    result = module.generate(schema)
    namespace = {}
    exec(result, namespace)  # noqa: S102 - runs the generated module
    assert namespace["ExtractionRequestBody"].__required_keys__ == {"datasetIds"}
    assert namespace["ExtractionRequestBody"].__optional_keys__ == {"preview"}
    assert namespace["ExtractionRequest"].__required_keys__ == {"wsId", "datasetIds"}
    assert schema == original
