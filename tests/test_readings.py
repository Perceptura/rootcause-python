"""Readings use the published operations and keep revisions, versions and whole override states."""

import json
from importlib.resources import files

import pytest

from rootcause.errors import RootCauseApiError
from rootcause.workspace import Source


def test_fix_a_csv_previews_then_applies_the_complete_state(api, transport):
    source = Source(transport, "ws", {"id": "table", "name": "Sales"})
    state = {"decode": {"kind": "delimited", "delimiter": ";"}, "columns": []}
    api.on("GET", "/api/v1/readings/table", {"reading": {"revision": 4}, "state": state})
    api.on("POST", "/api/v1/readings/table/preview", {"columns": ["date", "sales"], "rowsOut": 2})
    api.on("POST", "/api/v1/readings/table/apply", {"revision": 5, "dataVersionId": "v5"})
    view = source.get_reading()
    assert source.preview_reading(view["state"])["rowsOut"] == 2
    assert api.body_of("POST", "/preview") == {"workspaceId": "ws", "overrides": state}
    assert source.apply_reading(view["state"], expected_revision=view["reading"]["revision"])["revision"] == 5
    assert api.requests[0].url.params["workspaceId"] == "ws"
    assert json.loads(api.requests[-1].content) == {"workspaceId": "ws", "overrides": state, "expectedRevision": 4}


def test_workbook_proposals_keep_the_file_version_when_confirmed(api, transport):
    source = Source(transport, "ws", {"id": "book", "name": "Workbook"})
    proposal = {"id": "north", "name": "North", "spec": {}, "findings": [], "detectorVersion": "d1"}
    api.on("POST", "/api/v1/readings/detect", {"readings": [proposal], "findings": []})
    api.on("POST", "/api/v1/readings/preview", {"rowsOut": 2})
    api.on("POST", "/api/v1/readings/tables", {"tables": [{"tableId": "north-table"}]})
    detected = source.detect_tables(document_version_id="file-2")
    assert api.body_of("POST", "/detect") == {"workspaceId": "ws", "sourceId": "book", "documentVersionId": "file-2"}
    assert source.preview_table(detected["readings"][0], document_version_id="file-2")["rowsOut"] == 2
    assert api.body_of("POST", "/preview") == {"workspaceId": "ws", "sourceId": "book", "documentVersionId": "file-2", "proposal": proposal}
    tables = [{"name": "North", "proposal": detected["readings"][0]}]
    assert source.create_tables(tables, document_version_id="file-2")["tables"][0]["tableId"] == "north-table"
    assert json.loads(api.requests[-1].content) == {"workspaceId": "ws", "sourceId": "book", "documentVersionId": "file-2", "tables": tables}


def test_redetect_names_the_changed_file_and_the_revision(api, transport):
    source = Source(transport, "ws", {"id": "table"})
    api.on("POST", "/api/v1/readings/table/redetect", {"revision": 7, "dataVersionId": "v7"})
    assert source.redetect_reading("file-3", expected_revision=6)["revision"] == 7
    assert json.loads(api.requests[-1].content) == {"workspaceId": "ws", "documentVersionId": "file-3", "expectedRevision": 6}


def test_formula_inspection_includes_document_and_proposal_findings_once(api, transport):
    source = Source(transport, "ws", {"id": "book"})
    formula = {"kind": "formula", "field": "document", "message": "stale", "count": 1}
    api.on("POST", "/api/v1/readings/detect", {
        "readings": [{"findings": [formula, {"kind": "formula", "message": "stack-only"}, {"kind": "guess"}]}],
        "findings": [formula], "formulaFindings": [formula],
    })
    assert source.inspect_workbook_formulas() == [formula]
    assert api.body_of("POST", "/detect") == {"workspaceId": "ws", "sourceId": "book"}


def test_formula_inspection_uses_detection_even_without_proposals(api, transport):
    source = Source(transport, "ws", {"id": "book"})
    formula = {"kind": "formula", "field": "document", "message": "uncached", "count": 1}
    api.on("POST", "/api/v1/readings/detect", {"readings": [], "findings": [], "formulaFindings": [formula]})
    assert source.inspect_workbook_formulas() == [formula]


def test_detection_forwards_the_optional_reading_patch(api, transport):
    source = Source(transport, "ws", {"id": "table"})
    patch = {"decode": {"kind": "delimited", "delimiter": ";"}}
    detected = {"readings": [], "findings": []}
    api.on("POST", "/api/v1/readings/detect", detected)
    assert source.detect_tables(patch=patch) == detected
    assert api.body_of("POST", "/detect") == {"workspaceId": "ws", "sourceId": "table", "patch": patch}


def test_reading_and_document_tables_forward_workspace_and_version_queries(api, transport):
    source = Source(transport, "ws", {"id": "table"})
    view = {"reading": {"revision": 4}, "state": {}}
    tables = {"tables": [{"tableId": "table"}]}
    api.on("GET", "/api/v1/readings/table", view)
    api.on("GET", "/api/v1/readings/documents/table", tables)
    assert source.get_reading(document_version_id="file-2") == view
    assert dict(api.requests[-1].url.params) == {"workspaceId": "ws", "documentVersionId": "file-2"}
    assert source.document_tables() == tables
    assert dict(api.requests[-1].url.params) == {"workspaceId": "ws"}


def test_apply_preserves_the_transport_error_for_a_stale_revision(api, transport):
    source = Source(transport, "ws", {"id": "table"})
    problem = {"code": "conflict", "title": "Conflict", "detail": "Read the latest revision."}
    api.on("POST", "/api/v1/readings/table/apply", problem, status=409)
    with pytest.raises(RootCauseApiError) as error:
        source.apply_reading({"columns": []}, expected_revision=4)
    assert error.value.status == 409
    assert error.value.body == problem
    assert len(api.requests) == 1


@pytest.mark.parametrize("name,mutation,method,path", [
    ("get_reading", False, "GET", "/readings/{source_id}"),
    ("preview_reading", False, "POST", "/readings/{source_id}/preview"),
    ("apply_reading", True, "POST", "/readings/{source_id}/apply"),
    ("redetect_reading", True, "POST", "/readings/{source_id}/redetect"),
    ("detect_tables", False, "POST", "/readings/detect"),
    ("preview_table", False, "POST", "/readings/preview"),
    ("create_tables", True, "POST", "/readings/tables"),
    ("document_tables", False, "GET", "/readings/documents/{source_id}"),
    ("inspect_workbook_formulas", False, "POST", "/readings/detect"),
])
def test_reading_surface_classifies_each_call(name, mutation, method, path):
    surface = json.loads(files("rootcause.sandbox").joinpath("surface.json").read_text())
    call = surface["classes"]["Source"]["methods"][name]
    assert call["mutates"] is mutation
    assert [method, path] in call["routes"]
    assert call["sandbox_return"] == "value"
