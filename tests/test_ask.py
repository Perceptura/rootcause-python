"""Tests for rc.ask(...) and rc.fields.* typed prompts, constraints, resource resolution and errors."""

from __future__ import annotations

import pytest

import rootcause as rc
from rootcause.ask import set_ask_handler
from rootcause.errors import AskDeclined, AskTimedOut, InvalidArgumentError
from rootcause.ontology import Concept
from rootcause.twin import Twin
from rootcause.workspace import Connector, Dataset, Source, Workspace


@pytest.fixture(autouse=True)
def reset_handler():
    set_ask_handler(None)
    yield
    set_ask_handler(None)


def _workspace(api, transport) -> Workspace:
    ws_id = "ws-ask"
    api.on("GET", f"/api/v1/workspaces/{ws_id}/sources", {
        "data": [
            {"id": "src-1", "name": "Sales", "schema": [{"field": "date"}, {"field": "revenue"}, {"field": "region"}]},
            {"id": "src-2", "name": "Costs", "schema": [{"field": "date"}, {"field": "spend"}]},
        ],
    })
    api.on("GET", f"/api/v1/workspaces/{ws_id}/datasets", {
        "data": [
            {"id": "ds-1", "name": "Clean Sales", "schema": [{"field": "date"}, {"field": "net_revenue"}]},
        ],
    })
    api.on("GET", f"/api/v1/workspaces/{ws_id}/digital-twins", {
        "data": [
            {"id": "tw-1", "name": "Demand Twin", "type": "temporal"},
        ],
    })
    api.on("GET", "/api/v1/connectors", {
        "data": [
            {"id": "conn-1", "name": "Warehouse", "type": "PostgreSQL"},
        ],
    })
    api.on("GET", f"/api/v1/workspaces/{ws_id}/ontology/concepts", {
        "data": [
            {"id": "con-1", "name": "Revenue", "schemaType": "Number"},
        ],
    })
    return Workspace(transport, {"id": ws_id, "name": "Retail"})


def test_field_builders_emit_typed_control_shapes_with_constraints():
    assert rc.fields.number(
        "horizon", "Horizon", min=1, max=52, step=1, integer=True, unit="weeks", default=12, help="Weeks ahead",
    ) == {
        "kind": "number",
        "name": "horizon",
        "label": "Horizon",
        "min": 1,
        "max": 52,
        "step": 1,
        "integer": True,
        "unit": "weeks",
        "default": 12,
        "help": "Weeks ahead",
    }
    assert rc.fields.choice("mode", "Mode", ["fast", "thorough"], display="segmented", default="fast") == {
        "kind": "choice",
        "name": "mode",
        "label": "Mode",
        "options": ["fast", "thorough"],
        "display": "segmented",
        "default": "fast",
    }
    assert rc.fields.choice("regions", "Regions", ["EU", "US", "APAC"], multiple=True, display="select") == {
        "kind": "choice",
        "name": "regions",
        "label": "Regions",
        "options": ["EU", "US", "APAC"],
        "multiple": True,
        "display": "select",
    }
    assert rc.fields.range("threshold", "Threshold", 0.0, 1.0, step=0.05, default=0.5) == {
        "kind": "range",
        "name": "threshold",
        "label": "Threshold",
        "min": 0.0,
        "max": 1.0,
        "step": 0.05,
        "default": 0.5,
    }
    assert rc.fields.range("band", "Band", 0, 100, step=5, pair=True, default=[20, 80]) == {
        "kind": "range",
        "name": "band",
        "label": "Band",
        "min": 0,
        "max": 100,
        "step": 5,
        "pair": True,
        "default": [20, 80],
    }
    assert rc.fields.toggle("include_promo", "Include promotions", default=True, required=False) == {
        "kind": "toggle",
        "name": "include_promo",
        "label": "Include promotions",
        "default": True,
        "required": False,
    }
    assert rc.fields.date("cutoff", "Cutoff", precision="day", min="2026-01-01", max="2026-12-31") == {
        "kind": "date",
        "name": "cutoff",
        "label": "Cutoff",
        "precision": "day",
        "min": "2026-01-01",
        "max": "2026-12-31",
    }
    assert rc.fields.time_range("window", "Window", precision="day", min="2026-01-01", max="2026-12-31") == {
        "kind": "time-range",
        "name": "window",
        "label": "Window",
        "precision": "day",
        "min": "2026-01-01",
        "max": "2026-12-31",
    }
    assert rc.fields.text("note", "Note", multiline=True, max_length=200, required=False) == {
        "kind": "text",
        "name": "note",
        "label": "Note",
        "multiline": True,
        "maxLength": 200,
        "required": False,
    }
    assert rc.fields.resource("table", "Source table", "source", multiple=False) == {
        "kind": "resource",
        "name": "table",
        "label": "Source table",
        "resource": "source",
        "multiple": False,
    }
    assert rc.fields.column("target", "Target column", "table", multiple=True) == {
        "kind": "column",
        "name": "target",
        "label": "Target column",
        "of": "table",
        "multiple": True,
    }


def test_field_builders_reject_invalid_constraints():
    with pytest.raises(InvalidArgumentError):
        rc.fields.number("", "Empty")
    with pytest.raises(InvalidArgumentError):
        rc.fields.number("x", "X", min=10, max=5)
    with pytest.raises(InvalidArgumentError):
        rc.fields.number("x", "X", step=0)
    with pytest.raises(InvalidArgumentError):
        rc.fields.range("r", "R", 10, 5)
    with pytest.raises(InvalidArgumentError):
        rc.fields.choice("c", "C", [])
    with pytest.raises(InvalidArgumentError):
        rc.fields.choice("c", "C", ["a"], display="radio")  # type: ignore[arg-type]
    with pytest.raises(InvalidArgumentError):
        rc.fields.resource("t", "T", "invalid")  # type: ignore[arg-type]
    with pytest.raises(InvalidArgumentError):
        rc.fields.text("t", "T", max_length=0)


def test_ask_validates_form_structure_before_calling_handler():
    called = False

    def handler(ask):
        nonlocal called
        called = True
        return {"askId": ask["id"], "outcome": "answered", "values": {}}

    set_ask_handler(handler)

    with pytest.raises(InvalidArgumentError):
        rc.ask("", rc.fields.toggle("ok", "Ok"))
    with pytest.raises(InvalidArgumentError):
        rc.ask("Empty form")
    with pytest.raises(InvalidArgumentError):
        rc.ask("Duplicate", rc.fields.toggle("a", "A"), rc.fields.toggle("a", "Again"))
    with pytest.raises(InvalidArgumentError):
        rc.ask("Orphan column", rc.fields.column("col", "Column", "missing_table"))
    with pytest.raises(InvalidArgumentError):
        rc.ask("Bad timeout", rc.fields.toggle("a", "A"), timeout=0)
    assert not called


def test_ask_returns_single_typed_value_and_multi_field_dict():
    def handler(ask):
        if len(ask["fields"]) == 1:
            return {"askId": ask["id"], "outcome": "answered", "values": {"horizon": 16}}
        return {
            "askId": ask["id"],
            "outcome": "answered",
            "values": {
                "band": [10, 90],
                "mode": "segmented",
                "include_promo": True,
                "cutoff": "2026-06-01",
                "window": {"from": 1700000000000, "to": 1705000000000},
            },
        }

    set_ask_handler(handler)

    horizon = rc.ask(
        "How far ahead?",
        rc.fields.number("horizon", "Horizon", min=1, max=52, integer=True, unit="weeks"),
        why="Controls forecast length",
        timeout=60,
    )
    assert horizon == 16

    answers = rc.ask(
        "Configure analysis",
        rc.fields.range("band", "Confidence band", 0, 100, step=5, pair=True),
        rc.fields.choice("mode", "Mode", ["select", "segmented"], display="segmented"),
        rc.fields.toggle("include_promo", "Include promotions"),
        rc.fields.date("cutoff", "Cutoff", min="2026-01-01", max="2026-12-31"),
        rc.fields.time_range("window", "Window"),
        rc.fields.text("note", "Note", required=False),
    )
    assert answers == {
        "band": [10, 90],
        "mode": "segmented",
        "include_promo": True,
        "cutoff": "2026-06-01",
        "window": {"from": 1700000000000, "to": 1705000000000},
        "note": None,
    }


def test_ask_resolves_sdk_resources_and_dependent_columns(api, transport):
    ws = _workspace(api, transport)
    seen_options = {}

    def handler(ask):
        seen_options.update(ask.get("options", {}))
        return {
            "askId": ask["id"],
            "outcome": "answered",
            "values": {
                "table": "src-1",
                "metrics": ["revenue", "region"],
                "dataset": "ds-1",
                "twin": "tw-1",
                "connector": "conn-1",
                "concept": "con-1",
            },
        }

    set_ask_handler(handler)

    result = rc.ask(
        "Pick assets",
        rc.fields.resource("table", "Source table", "source"),
        rc.fields.column("metrics", "Metric columns", "table", multiple=True),
        rc.fields.resource("dataset", "Dataset", "dataset"),
        rc.fields.resource("twin", "Twin", "digitalTwin"),
        rc.fields.resource("connector", "Connector", "connector"),
        rc.fields.resource("concept", "Concept", "ontologyConcept"),
        workspace=ws,
    )

    assert isinstance(result["table"], Source)
    assert result["table"].id == "src-1"
    assert result["metrics"] == ["revenue", "region"]
    assert isinstance(result["dataset"], Dataset)
    assert result["dataset"].id == "ds-1"
    assert isinstance(result["twin"], Twin)
    assert result["twin"].id == "tw-1"
    assert isinstance(result["connector"], Connector)
    assert result["connector"].id == "conn-1"
    assert isinstance(result["concept"], Concept)
    assert result["concept"].id == "con-1"
    assert seen_options["table"][0]["columns"] == ["date", "revenue", "region"]


def test_ask_rejects_out_of_bounds_or_unknown_column_answers(api, transport):
    ws = _workspace(api, transport)

    set_ask_handler(lambda ask: {"askId": ask["id"], "outcome": "answered", "values": {"table": "src-1", "col": "nope"}})
    with pytest.raises(InvalidArgumentError):
        rc.ask(
            "Pick column",
            rc.fields.resource("table", "Table", "source"),
            rc.fields.column("col", "Column", "table"),
            workspace=ws,
        )

    set_ask_handler(lambda ask: {"askId": ask["id"], "outcome": "answered", "values": {"horizon": 99}})
    with pytest.raises(InvalidArgumentError):
        rc.ask("Horizon", rc.fields.number("horizon", "Horizon", min=1, max=52))


def test_ask_raises_typed_errors_on_decline_and_timeout():
    set_ask_handler(lambda ask: {"askId": ask["id"], "outcome": "declined", "values": {}})
    with pytest.raises(AskDeclined) as declined:
        rc.ask("Confirm", rc.fields.toggle("ok", "Ok"))
    assert isinstance(declined.value, PermissionError)
    assert isinstance(declined.value, rc.RootCauseError)

    set_ask_handler(lambda _ask: None)
    with pytest.raises(AskTimedOut) as timed_out:
        rc.ask("Confirm", rc.fields.toggle("ok", "Ok"), timeout=5)
    assert isinstance(timed_out.value, TimeoutError)
    assert isinstance(timed_out.value, rc.RootCauseError)
