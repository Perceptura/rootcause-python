"""Quick build and saved Anchor SQL: the request each call sends and how the sandbox classifies it."""

import json
import sys
from pathlib import Path

import pytest

from rootcause.errors import InvalidArgumentError, RootCauseApiError
from rootcause.ontology import Ontology
from rootcause.workspace import Workspace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

SPEC = {"version": 1, "outcomes": ["c_sales"], "anchors": [{"conceptId": "c_date", "mode": "group", "grain": "week"}], "exclude": [], "aggregations": {}}


def test_plan_dataset_sends_one_spec_with_named_anchors_as_concepts(api, transport):
    plan = {"spec": SPEC, "anchorOptions": [], "errors": []}
    api.on("POST", "/api/v1/workspaces/ws1/datasets/plan", {"data": plan})

    answer = Workspace(transport, {"id": "ws1"}).plan_dataset(
        ["Sales"], anchors=[{"conceptId": "Date", "grain": "week"}, "Store"], aggregations={"Sales": "sum"}
    )

    assert answer == plan
    assert api.body_of("POST", "/datasets/plan") == {
        "spec": {
            "outcomes": ["Sales"],
            "anchors": [{"conceptId": "Date", "grain": "week"}, {"conceptId": "Store"}],
            "exclude": [],
            "aggregations": {"Sales": "sum"},
        }
    }


def test_outcomes_alone_plan_with_no_anchors(api, transport):
    api.on("POST", "/api/v1/workspaces/ws1/datasets/plan", {"data": {"spec": SPEC}})

    Workspace(transport, {"id": "ws1"}).plan_dataset(["Sales"])

    assert api.body_of("POST", "/datasets/plan")["spec"]["anchors"] == []


def test_create_dataset_from_plan_saves_the_planned_spec(api, transport):
    built = {"datasetId": "dv1", "name": "Sales by week", "sql": "SELECT 1", "grain": "week", "twinType": "temporal"}
    api.on("POST", "/api/v1/workspaces/ws1/datasets/quick-build", {"data": built}, status=201)
    workspace = Workspace(transport, {"id": "ws1"})

    assert workspace.create_dataset_from_plan("Sales by week", {"spec": SPEC}) == built
    assert api.body_of("POST", "/quick-build") == {"name": "Sales by week", "spec": SPEC}

    workspace.create_dataset_from_plan("Sales by week", SPEC, into="dv_empty")
    assert json.loads(api.requests[-1].content) == {"name": "Sales by week", "spec": SPEC, "intoDatasetId": "dv_empty"}


def test_save_as_dataset_posts_the_statement_for_the_workspace(api, transport):
    document = {"id": "dv2", "name": "Monthly revenue"}
    api.on("POST", "/api/v1/workspaces/ws1/datasets/anchor-sql", {"data": document}, status=201)
    statement = 'SELECT time(month), sum("Revenue") GROUP BY time(month)'

    assert Ontology(transport, "ws1").save_as_dataset("Monthly revenue", statement) == document
    assert api.body_of("POST", "/anchor-sql") == {"name": "Monthly revenue", "anchorSql": statement}


def test_save_as_dataset_refuses_an_empty_statement_before_asking(api, transport):
    with pytest.raises(InvalidArgumentError, match="statement= is empty"):
        Ontology(transport, "ws1").save_as_dataset("Empty", "  ")
    assert api.requests == []


def test_a_statement_that_does_not_compile_is_an_api_error_with_its_code(api, transport):
    problem = {"title": "Unprocessable Entity", "detail": "No concept named Revnue.", "code": "unknown_concept", "suggestedQuery": 'SELECT "Revenue"'}
    api.on("POST", "/api/v1/workspaces/ws1/datasets/anchor-sql", problem, status=422)

    with pytest.raises(RootCauseApiError) as raised:
        Ontology(transport, "ws1").save_as_dataset("Revenue", 'SELECT "Revnue"')

    assert raised.value.body["code"] == "unknown_concept"
    assert raised.value.body["suggestedQuery"] == 'SELECT "Revenue"'


def test_the_saves_ask_for_confirmation_and_the_plan_does_not():
    from generate_sandbox_surface import build

    surface = json.loads(build()[0])
    workspace, ontology = surface["classes"]["Workspace"]["methods"], surface["classes"]["Ontology"]["methods"]
    assert workspace["plan_dataset"]["mutates"] is False
    assert workspace["create_dataset_from_plan"]["mutates"] is True
    assert ontology["save_as_dataset"]["mutates"] is True
    assert ontology["save_as_dataset"]["routes"] == [["POST", "/workspaces/{workspace_id}/datasets/anchor-sql"]]
