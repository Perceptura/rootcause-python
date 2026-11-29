"""Public document jobs preserve schemas and confirm only the calls that write."""

from __future__ import annotations

import json
from importlib.resources import files
from typing import get_type_hints

import pytest

from rootcause._reading_types import PublicDocumentExtractionRequestBody
from rootcause.errors import RootCauseApiError
from rootcause.workspace import Workspace


def test_extraction_methods_use_the_generated_public_body():
    request_type = PublicDocumentExtractionRequestBody
    assert request_type.__required_keys__ == {"datasetIds", "extractionMode"}
    assert "wsId" not in request_type.__annotations__
    surface = json.loads(files("rootcause.sandbox").joinpath("surface.json").read_text())
    stub = {}
    exec(files("rootcause.sandbox").joinpath("rootcause.pyi").read_text(), stub)  # noqa: S102 - runs the generated stub
    for method in ("preview_document_extraction", "documents_to_dataset"):
        assert get_type_hints(getattr(Workspace, method))["request"] is request_type
        parameters = surface["classes"]["Workspace"]["methods"][method]["params"]
        assert next(parameter["type"] for parameter in parameters if parameter["name"] == "request") == request_type.__name__
        assert get_type_hints(getattr(stub["Workspace"], method), stub)["request"] is stub[request_type.__name__]


def test_document_detection_and_suggestions_are_typed_values(api, transport):
    ws = Workspace(transport, {"id": "ws", "name": "Documents"})
    path = "/api/v1/workspaces/ws/document-extractions"
    api.on("POST", f"{path}/detect-tables", {"tables": [], "documents": [{"sourceId": "doc", "status": "pending"}]})
    api.on("POST", f"{path}/suggest-schema", {"columns": [{"name": "Amount", "dtype": "number", "examples": [["total", "Amount"]]}], "evidence": []})
    api.on("POST", f"{path}/suggest-entity-types", {"entityTypes": [{"name": "Fee", "columns": []}], "evidence": []})
    assert ws.detect_document_tables(["doc"])["documents"][0]["status"] == "pending"
    assert api.body_of("POST", "/detect-tables") == {"sourceIds": ["doc"]}
    assert ws.suggest_document_schema(["doc"])["columns"][0]["examples"] == [["total", "Amount"]]
    assert api.body_of("POST", "/suggest-schema") == {"sourceIds": ["doc"]}
    assert ws.suggest_document_entity_types(["doc"])["entityTypes"][0]["name"] == "Fee"
    assert api.body_of("POST", "/suggest-entity-types") == {"sourceIds": ["doc"]}


def test_document_preview_create_and_append_return_runs_without_claiming_completion(api, transport):
    ws = Workspace(transport, {"id": "ws"})
    path = "/api/v1/workspaces/ws/document-extractions"
    request = {"datasetIds": ["doc"], "extractionMode": "schema", "columns": [{"name": "Amount", "dtype": "number"}]}
    api.on("POST", f"{path}/preview", {"preview": True, "tables": [{"rowCount": 1}]})
    api.on("POST", f"{path}/extract", {"preview": False, "runId": "extract-1", "datasetIds": ["table"]})
    api.on("POST", f"{path}/append", {"runId": "append-1", "appendedDocumentCount": 1, "skippedCount": 2})
    assert ws.preview_document_extraction(request)["preview"] is True
    assert json.loads(api.requests[-1].content) == request
    assert ws.documents_to_dataset(request)["runId"] == "extract-1"
    assert json.loads(api.requests[-1].content) == request
    assert ws.append_documents_to_extraction("table", ["doc2"])["skippedCount"] == 2
    assert json.loads(api.requests[-1].content) == {"targetId": "table", "documentIds": ["doc2"]}


def test_document_extraction_preserves_the_transport_access_refusal(api, transport):
    ws = Workspace(transport, {"id": "ws"})
    problem = {"code": "scope_missing", "title": "Forbidden", "detail": "Write access is required."}
    api.on("POST", "/api/v1/workspaces/ws/document-extractions/extract", problem, status=403)
    with pytest.raises(RootCauseApiError) as error:
        ws.documents_to_dataset({"datasetIds": ["doc"], "extractionMode": "auto_tables"})
    assert error.value.status == 403
    assert error.value.body == problem
    assert len(api.requests) == 1


@pytest.mark.parametrize("method,operation", [
    ("suggest_document_schema", "suggest-schema"),
    ("suggest_document_entity_types", "suggest-entity-types"),
])
def test_document_suggestion_timeout_keeps_its_code_without_retrying(api, transport, method, operation):
    ws = Workspace(transport, {"id": "ws"})
    problem = {
        "status": 422,
        "code": "query_timeout",
        "kind": "agent_fixable",
        "title": "Validation Error",
        "detail": "The document suggestion exceeded its request limit",
    }
    api.on("POST", f"/api/v1/workspaces/ws/document-extractions/{operation}", problem, status=422)
    with pytest.raises(RootCauseApiError) as error:
        getattr(ws, method)(["doc"])
    assert error.value.status == 422
    assert error.value.body == problem
    assert api.body_of("POST", f"/{operation}") == {"sourceIds": ["doc"]}
    assert len(api.requests) == 1


def test_document_surface_retains_confirmed_writes_and_read_only_previews():
    surface = json.loads(files("rootcause.sandbox").joinpath("surface.json").read_text())
    methods = surface["classes"]["Workspace"]["methods"]
    for name in ["detect_document_tables", "suggest_document_schema", "suggest_document_entity_types", "preview_document_extraction", "documents_to_dataset", "append_documents_to_extraction"]:
        assert methods[name]["mutates"] is (name in {"documents_to_dataset", "append_documents_to_extraction"})
        assert methods[name]["sandbox_return"] == "value"
        assert methods[name]["routes"]


@pytest.mark.parametrize("method,operation", [
    ("suggest_document_schema", "suggest-schema"),
    ("suggest_document_entity_types", "suggest-entity-types"),
])
@pytest.mark.parametrize("code,status", [("request_rejected", 422), ("not_found", 404), ("internal_error", 500)])
def test_failed_suggestion_is_not_started_again(api, transport, method, operation, code, status):
    ws = Workspace(transport, {"id": "ws"})
    problem = {"status": status, "code": code, "title": "Suggestion failed", "detail": "The document suggestion failed"}
    api.on("POST", f"/api/v1/workspaces/ws/document-extractions/{operation}", problem, status=status)
    with pytest.raises(RootCauseApiError) as error:
        getattr(ws, method)(["doc"])
    assert error.value.status == status
    assert error.value.body == problem
    assert len(api.requests) == 1
