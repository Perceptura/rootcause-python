"""Public recipe calls preserve versions, commands and the sandbox permission boundary."""

import json
import sys
from pathlib import Path
from typing import get_type_hints

import httpx
import pandas as pd
import pytest

from rootcause import _guard
from rootcause._recipe_contracts import SettingsPatchBody
from rootcause.workspace import Dataset, Workspace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))


def dataset(transport):
    return Dataset(transport, "ws1", {"id": "recipe1", "name": "Orders"})


def test_dataset_schema_reads_the_published_schema_entries(api, transport):
    entries = [{"field": "amount", "type": "Number"}]
    api.on("GET", "/api/v1/workspaces/ws1/datasets/recipe1/schema", {"data": {"schemaEntries": entries}})
    assert dataset(transport).schema.to_dict("records") == entries


@pytest.mark.parametrize("latest, query", [("rv_7", {"recipeVersionId": "rv_7"}), (None, {})])
def test_to_frame_reads_the_latest_built_version_and_the_latest_rows_before_a_first_build(api, transport, latest, query):
    blob = _guard.to_parquet(pd.DataFrame({"amount": [1, 2]}))
    api.on("GET", "/api/v1/workspaces/ws1/datasets/recipe1/export/parquet", lambda _r: httpx.Response(200, content=blob))
    frame = Dataset(transport, "ws1", {"id": "recipe1", "name": "Orders", "latestVersionId": latest}).to_frame()
    assert frame["amount"].tolist() == [1, 2]
    assert dict(api.requests[-1].url.params) == query


def test_build_returns_the_pending_handle_without_polling_or_losing_the_key(api, transport):
    api.on("POST", "/api/v1/recipes/recipe1/build", {"version": "building", "jobId": "job1"})
    result = dataset(transport).build(force=True, idempotency_key="retry-key")
    assert result == {"version": "building", "jobId": "job1"}
    assert api.body_of("POST", "/build") == {"force": True}
    assert api.requests[0].headers["Idempotency-Key"] == "retry-key"
    assert len(api.requests) == 1


def test_add_step_preserves_the_typed_operation(api, transport):
    step = {"id": "trim", "sourceId": "orders", "config": {"type": "LIMIT", "n": 25}}
    state = {"recipeId": "recipe1", "steps": [step], "settings": {}, "updatedAt": "now"}
    api.on("POST", "/api/v1/recipes/recipe1/steps", state)
    assert dataset(transport).add_step(step, position=0, idempotency_key="step-key") == state
    assert api.body_of("POST", "/steps") == {"step": step, "position": 0}


def test_settings_accepts_the_generated_public_body_without_a_recipe_id():
    settings = get_type_hints(Dataset.update_settings)["settings"]
    assert settings is SettingsPatchBody
    assert settings.__required_keys__ == frozenset()
    assert "recipeId" not in get_type_hints(settings)
    assert get_type_hints(settings)["followMySources"] == bool | None


def test_versions_returns_the_cursor_and_frozen_version_unmodified(api, transport):
    page = {"items": [{"id": "v2"}], "nextCursor": "next-page"}
    api.on("GET", "/api/v1/recipes/recipe1/versions", page)
    assert dataset(transport).versions(cursor="previous", limit=2) == page
    assert dict(api.requests[0].url.params) == {"cursor": "previous", "limit": "2"}


@pytest.mark.parametrize("action,suffix", [("read_rows", "slice"), ("trace_cells", "trace")])
def test_scoped_row_reads_keep_entity_and_time_filters(api, transport, action, suffix):
    api.on("POST", "/api/v1/recipes/versions/v1/" + suffix, {})
    window = {"from": "2026-01-01", "to": "2026-02-01"}
    getattr(dataset(transport), action)("v1", ["sales"], entity_filter={"shop": ["A"]}, time_range=window)
    body = api.body_of("POST", "/" + suffix)
    assert body["entityFilter"] == {"shop": ["A"]}
    assert body["timeRange"] == window


def test_prepare_rows_supports_column_selection_without_a_fingerprint(api, transport):
    api.on("POST", "/api/v1/recipes/versions/v1/prepare-rows", {})
    dataset(transport).prepare_rows("v1", None, [{"sales": None}], columns=["sales"])
    assert api.body_of("POST", "/prepare-rows") == {"rows": [{"sales": None}], "columns": ["sales"]}


@pytest.mark.parametrize("action,method,suffix,body", [
    (lambda d: d.draft(), "GET", "/recipe1/draft", None),
    (lambda d: d.version("v1"), "GET", "/versions/v1", None),
    (lambda d: d.holders("v1"), "GET", "/versions/v1/holders", None),
    (lambda d: d.check_stale("v1"), "POST", "/versions/v1/stale", None),
    (lambda d: d.preview(sample_rows=50, row_limit=10), "POST", "/recipe1/preview", {"sampleRows": 50, "rowLimit": 10}),
    (lambda d: d.archive(), "POST", "/recipe1/archive", None),
    (lambda d: d.restore(), "POST", "/recipe1/restore", None),
    (lambda d: d.keep_materialised("v1"), "PUT", "/versions/v1/keep-materialised", None),
    (lambda d: d.stop_keeping_materialised("v1"), "DELETE", "/versions/v1/keep-materialised", None),
    (lambda d: d.version_setting("reader1"), "GET", "/recipe1/containers/reader1/version-setting", None),
    (lambda d: d.read_rows("v1", ["sales"], offset=2, limit=5), "POST", "/versions/v1/slice", {"columns": ["sales"], "offset": 2, "limit": 5}),
    (lambda d: d.prepare_rows("v1", "fingerprint", [{"sales": 5}]), "POST", "/versions/v1/prepare-rows", {"outputFingerprint": "fingerprint", "rows": [{"sales": 5}]}),
    (lambda d: d.trace_cells("v1", ["sales"], offset=2, limit=5), "POST", "/versions/v1/trace", {"columns": ["sales"], "offset": 2, "limit": 5}),
    (lambda d: d.set_prep_override("default:FILL:sales", False), "PUT", "/recipe1/prep-overrides/default:FILL:sales", {"value": False}),
    (lambda d: d.clear_prep_override("default:FILL:sales"), "DELETE", "/recipe1/prep-overrides/default:FILL:sales", None),
    (lambda d: d.update_settings({"followMySources": True}), "PATCH", "/recipe1/settings", {"followMySources": True}),
    (lambda d: d.set_version_setting("reader1", {"mode": "followLatest"}), "PUT", "/recipe1/containers/reader1/version-setting", {"mode": "followLatest"}),
])
def test_recipe_call_uses_the_public_path_and_preserves_its_result(api, transport, action, method, suffix, body):
    response = {"answer": "kept", "nextOffset": 7}
    api.on(method, "/api/v1/recipes" + suffix, response)
    assert action(dataset(transport)) == response
    request = api.requests[0]
    assert (json.loads(request.content) if request.content else None) == body
    if method in {"PUT", "PATCH", "DELETE"}:
        assert request.headers["Idempotency-Key"]


def test_query_sql_names_every_table_and_retains_receipts(api, transport):
    result = {"columns": ["total"], "rows": [{"total": 12}], "pins": [{"sourceId": "source1", "dataVersion": "v1"}]}
    api.on("POST", "/api/v1/recipes/query", result)
    workspace = Workspace(transport, {"id": "ws1"})
    assert workspace.query_sql('SELECT COUNT(*) AS total FROM "source1"', ["source1"], limit=20) == result
    assert api.body_of("POST", "/query") == {"sql": 'SELECT COUNT(*) AS total FROM "source1"', "tableIds": ["source1"], "limit": 20}


def test_link_sources_retains_partial_adoption_information(api, transport):
    response = {"linked": 1, "alreadyLinked": 2, "adoptionFailed": True}
    api.on("POST", "/api/v1/workspaces/ws1/sources/link", {"data": response})
    assert Workspace(transport, {"id": "ws1"}).link_sources(["source1"], parent_source_id="folder1") == response
    assert api.body_of("POST", "/link") == {"sourceIds": ["source1"], "parentSourceId": "folder1"}


def test_create_dataset_uses_the_workspace_owner_and_document_envelope(api, transport):
    response = {"id": "created", "name": "Orders", "sources": [], "operations": []}
    api.on("POST", "/api/v1/workspaces/ws1/datasets", {"data": response})
    assert Workspace(transport, {"id": "ws1"}).create_dataset("Orders", [], [], idempotency_key="create-key") == response
    assert api.body_of("POST", "/datasets") == {"name": "Orders", "sources": [], "operations": []}
    assert api.requests[0].headers["Idempotency-Key"] == "create-key"


def test_update_definition_keeps_null_clears_and_anchor_on_the_workspace_owner(api, transport):
    response = {"id": "recipe1", "name": "Orders", "description": "", "anchorConceptId": "anchor1"}
    api.on("PATCH", "/api/v1/workspaces/ws1/datasets/recipe1", {"data": response})
    changes = {"description": None, "anchorConceptId": "anchor1"}
    assert dataset(transport).update_definition(changes) == response
    assert api.body_of("PATCH", "/recipe1") == changes


def test_recipe_writes_are_classified_and_reads_do_not_ask_for_confirmation():
    from generate_sandbox_surface import build

    surface = json.loads(build()[0])
    assert surface["classes"]["Workspace"]["methods"]["link_sources"]["mutates"] is True
    create = surface["classes"]["Workspace"]["methods"]["create_dataset"]
    assert create["mutates"] is True
    assert create["routes"]
    methods = surface["classes"]["Dataset"]["methods"]
    for name in ("build", "add_step", "set_prep_override", "clear_prep_override", "update_settings", "set_version_setting", "update_definition"):
        assert methods[name]["mutates"] is True
        assert methods[name]["routes"]
    for name in ("draft", "version", "versions", "read_rows", "prepare_rows", "trace_cells"):
        assert methods[name]["mutates"] is False
        assert methods[name]["sandbox_return"] == "value"
