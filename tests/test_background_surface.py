import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_background_surface_routes_and_effects():
    surface = json.loads((ROOT / "rootcause/sandbox/surface.json").read_text())
    methods = surface["classes"]["Workspace"]["methods"]
    assert methods["background_run"]["sandbox_return"] == "value"
    assert methods["wait_for_background_run"]["long_running"] is True
    assert methods["wait_for_background_run"]["mutates"] is False
    assert methods["cancel_background_run"]["mutates"] is True
    assert methods["cancel_background_run"]["routes"] == [["POST", "/workspaces/{workspace_id}/jobs/{run_id}/cancel"]]
    assert "class BackgroundJob(TypedDict):" in (ROOT / "rootcause/sandbox/rootcause.pyi").read_text()


def test_discovery_surface_has_real_routes_and_write_gates():
    surface = json.loads((ROOT / "rootcause/sandbox/surface.json").read_text())
    for name in ("usage",):
        assert surface["functions"][name]["routes"]
        assert surface["functions"][name]["mutates"] is False
    for name in ("search_datasets", "recommended_views", "describe_system", "search_conversations", "conversation", "search_docs", "documentation_page"):
        assert surface["classes"]["Workspace"]["methods"][name]["routes"]
    for name in ("test_endpoint", "propose_request_binding", "verify_request_binding"):
        assert surface["classes"]["Connector"]["methods"][name]["mutates"] is True
    assert surface["classes"]["Connector"]["methods"]["api_catalog"]["mutates"] is False
    assert surface["classes"]["Connector"]["methods"]["api_catalog"]["sandbox_return"] == "value"


def test_public_types_are_derived_from_schema():
    spec = importlib.util.spec_from_file_location("public_types_generator", ROOT / "scripts/generate_public_types.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    text = module.generate({
        "BackgroundJob": {"type": "object", "required": ["id"], "properties": {"id": {"type": "string"}, "progress": {"type": "integer"}}},
        "BackgroundJobCancellation": {"type": "object", "properties": {"status": {"type": "string", "enum": ["cancelled"]}}},
    }, roots=("BackgroundJob", "BackgroundJobCancellation"))
    assert "id: str" in text
    assert "progress: NotRequired[int]" in text
    assert "Literal['cancelled']" in text


def test_public_types_keep_inherited_fields_and_union_dependencies():
    spec = importlib.util.spec_from_file_location("public_types_generator", ROOT / "scripts/generate_public_types.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    text = module.generate({
        "Base": {"type": "object", "required": ["id"], "properties": {"id": {"type": "string"}}},
        "Child": {"type": "object", "allOf": [{"$ref": "#/components/schemas/Base"}], "properties": {"name": {"type": "string"}}},
        "Answer": {"oneOf": [{"$ref": "#/components/schemas/Child"}, {"type": "null"}]},
    }, roots=("Answer",))
    assert "id: str" in text
    assert "name: NotRequired[str]" in text
    assert text.index("class Child") < text.index("Answer =")


def test_public_types_preserve_openapi_31_map_values():
    spec = importlib.util.spec_from_file_location("public_types_generator", ROOT / "scripts/generate_public_types.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    text = module.generate({
        "Probe": {"type": "object", "properties": {
            "queryParams": {"type": "object", "unevaluatedProperties": {"type": "string"}},
            "pathParams": {"type": "object", "additionalProperties": {"type": "string"}},
        }},
    }, roots=("Probe",))
    assert "queryParams: NotRequired[dict[str, str]]" in text
    assert "pathParams: NotRequired[dict[str, str]]" in text
