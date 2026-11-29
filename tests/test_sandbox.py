"""@rc.endpoint, and the generated sandbox surface: fresh, complete, and true to the requests made."""

import json
import re
import sys
from importlib.resources import files
from pathlib import Path

import pytest

import rootcause as rc
from rootcause.errors import InvalidArgumentError
from rootcause.sandbox import _endpoints

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import generate_sandbox_surface


@pytest.fixture(autouse=True)
def empty_registry():
    saved = dict(_endpoints)
    _endpoints.clear()
    yield
    _endpoints.clear()
    _endpoints.update(saved)


@pytest.fixture(scope="module")
def built():
    return generate_sandbox_surface.build()


@pytest.fixture(scope="module")
def surface(built):
    return json.loads(built[0])


def test_endpoint_registers_the_function_and_returns_it_unchanged():
    def forecast(weeks: int = 26) -> int:
        return weeks * 2

    forecast.__qualname__ = "forecast"  # as defined at the top of app.py
    marked = rc.endpoint(forecast)

    assert marked is forecast
    assert marked(3) == 6
    assert rc.endpoints() == {"forecast": forecast}


def test_endpoints_is_a_copy_of_the_registry():
    def summary():
        return {}

    summary.__qualname__ = "summary"
    rc.endpoint(summary)
    rc.endpoints().clear()

    assert list(rc.endpoints()) == ["summary"]


def test_endpoint_refuses_a_nested_function_or_a_non_function():
    def nested():
        return None

    with pytest.raises(InvalidArgumentError, match="top-level function"):
        rc.endpoint(nested)
    with pytest.raises(InvalidArgumentError, match="top-level function"):
        rc.endpoint("forecast")
    assert rc.endpoints() == {}


def test_the_committed_surface_and_stub_match_a_fresh_generation(built):
    surface, stub, package = built
    shipped = files("rootcause.sandbox")
    assert not package.unresolved, sorted(package.unresolved)
    assert shipped.joinpath("surface.json").read_text() == surface, "run scripts/generate_sandbox_surface.py"
    assert shipped.joinpath("rootcause.pyi").read_text() == stub, "run scripts/generate_sandbox_surface.py"


def test_the_surface_has_the_shape_the_host_reads(surface):
    assert set(surface) >= {"sdk_version", "functions", "classes", "excluded"}
    members = [*surface["functions"].values()]
    for entry in surface["classes"].values():
        members += entry["methods"].values()
        for attribute in entry["attributes"].values():
            assert set(attribute) == {"type", "sandbox_return", "routes"}
    for member in members:
        written = {"permission"} if member["mutates"] else set()
        assert set(member) == {"params", "returns", "routes", "mutates", "long_running", "sandbox_return", *written}
        assert member["sandbox_return"] in {"handle", "records", "value"}
        for param in member["params"]:
            assert set(param) == {"name", "type", "default", "kind", "asset_id", "egress"}


def test_the_surface_reads_its_answers_from_the_annotations(surface):
    functions, classes = surface["functions"], surface["classes"]
    assert functions["workspace"]["sandbox_return"] == "handle"
    assert functions["workspaces"]["sandbox_return"] == "records"
    assert functions["set"]["routes"] == [] and functions["set"]["sandbox_return"] == "value"
    forecast = classes["Twin"]["methods"]["forecast"]
    assert (forecast["long_running"], forecast["mutates"], forecast["returns"]) == (True, False, "ForecastResult")
    assert ["POST", "/workspaces/{workspace_id}/simulations"] in forecast["routes"]
    assert classes["ForecastResult"]["methods"]["to_frame"]["sandbox_return"] == "records"
    assert classes["_Collection"]["methods"]["__getitem__"]["sandbox_return"] == "handle"
    assert classes["Twin"]["methods"]["group"]["params"][0]["asset_id"] is True
    assert classes["Twin"]["attributes"]["name"] == {"type": "str", "sandbox_return": "value", "routes": []}


def test_what_cannot_run_in_the_sandbox_is_excluded_with_a_reason(surface):
    excluded = surface["excluded"]
    for name in ["login", "discover", "load_twin", "Twin.save", "Twin.console", "Workspace.upload", "Source.extend"]:
        assert excluded[name]
    for class_name, method in [("Twin", "train"), ("Workspace", "create_twin"), ("EnvSubset", "save"), ("Group", "update"), ("Group", "delete")]:
        entry = surface["classes"][class_name]["methods"][method]
        assert entry["mutates"] is True
        assert entry["routes"]
    assert "__iter__" not in surface["classes"]["_Collection"]["methods"]
    assert not any(name.startswith("_") for name in surface["functions"])


def test_every_write_carries_a_permission_class_and_no_read_does(surface):
    members = [*surface["functions"].values()]
    for entry in surface["classes"].values():
        members += entry["methods"].values()
    writes = [member for member in members if member["mutates"]]
    assert writes
    for member in members:
        if member["mutates"]:
            assert member["permission"] in {"normal", "heavy", "destructive"}
        else:
            assert "permission" not in member
    assert generate_sandbox_surface.permission_problems(surface) == []


def test_heavy_and_destructive_writes_are_the_code_mode_spec_table(surface):
    classed: dict[str, set[str]] = {"normal": set(), "heavy": set(), "destructive": set()}
    for name, entry in surface["functions"].items():
        if entry["mutates"]:
            classed[entry["permission"]].add(name)
    for class_name, entry in surface["classes"].items():
        for name, method in entry["methods"].items():
            if method["mutates"]:
                classed[method["permission"]].add(f"{class_name}.{name}")
    assert classed["heavy"] == {
        "Twin.train", "Graph.train", "Twin.retrain", "Twin.discover", "Dataset.build",
        "Connector.materialise", "Connector.copy", "Connector.sync", "Twin.score", "Twin.score_prediction",
        "Workspace.documents_to_dataset", "Workspace.append_documents_to_extraction", "Ontology.enrich_location",
    }
    assert classed["destructive"] == {"Twin.delete", "Group.delete", "Connector.unmount"}
    assert {"Workspace.create_twin", "Ontology.apply", "Dataset.archive", "Group.save", "Graph.pin"} <= classed["normal"]


def test_a_simulation_is_an_execute_never_a_classed_write(surface):
    simulations = ["forecast", "intervene", "optimise", "root_cause", "explain", "anomalies", "best_action", "monitor"]
    members = [("Twin", "predict"), *((cls, name) for cls in ("Twin", "EnvSubset", "Group") for name in simulations)]
    for class_name, name in members:
        method = surface["classes"][class_name]["methods"][name]
        assert ["POST", "/workspaces/{workspace_id}/simulations"] in method["routes"], f"{class_name}.{name}"
        assert (method["mutates"], method["long_running"]) == (False, True), f"{class_name}.{name}"
        assert "permission" not in method
        assert f"{class_name}.{name}" not in surface["notes"]


def test_generation_fails_on_a_write_without_a_class(surface):
    doctored = json.loads(json.dumps(surface))
    methods = doctored["classes"]["Twin"]["methods"]
    del methods["train"]["permission"]
    methods["delete"]["permission"] = "irreversible"
    methods["forecast"]["permission"] = "heavy"
    problems = generate_sandbox_surface.permission_problems(doctored)
    assert len(problems) == 3
    assert any(p.startswith("Twin.train writes but has no permission class") for p in problems)
    assert any(p.startswith("Twin.delete writes but has no permission class") for p in problems)
    assert any(p.startswith("Twin.forecast does not write") for p in problems)


def test_a_permission_entry_for_a_member_that_does_not_write_fails_generation(surface, monkeypatch):
    monkeypatch.setitem(generate_sandbox_surface.PERMISSION, "Twin.forecast", "heavy")
    assert generate_sandbox_surface.permission_problems(surface) == [
        "PERMISSION names Twin.forecast, which is not a write in the surface"
    ]


def test_the_stub_has_no_decorators_and_types_frames_as_records(built):
    stub = built[1]
    assert "@" not in stub
    assert "DataFrame" not in stub
    assert "def endpoint(fn: _F) -> _F: ..." in stub
    assert "    def forecast(self, horizon: int," in stub


def test_sandbox_mutations_are_named_and_do_not_admit_other_areas(surface):
    for class_name, entry in surface["classes"].items():
        for name, method in entry["methods"].items():
            if method["mutates"]:
                assert surface["notes"][f"{class_name}.{name}"]
    for name in [
        "Workspace.add_connector", "Connector.import_table", "Connector.import_query",
        "Connector.run_import", "Connector.direct_query_table", "Connector.create_direct_query_source",
        "Source.delete", "Dataset.delete", "Ontology.override", "Ontology.revert",
        "Concept.override", "Concept.revert", "Twin.rename", "Twin.run_pipeline", "Twin.update", "Twin.ask",
    ]:
        assert surface["excluded"][name]
        class_name, method = name.split(".")
        assert method not in surface["classes"][class_name]["methods"]
    assert "credentials" in surface["excluded"]["Workspace.add_connector"]


@pytest.mark.parametrize("parameter", ["credentials", "password", "client_secret", "access_token", "api_key"])
def test_credential_arguments_are_excluded_even_for_an_admitted_write(parameter):
    import griffe

    module = griffe.visit("example", Path("example.py"), f"def train({parameter}: str) -> str: ...")
    function = module.members["train"]
    assert "credentials" in generate_sandbox_surface.exclusion("Twin.train", function, list(function.parameters))


def test_unpublished_summary_properties_are_not_promised_to_sandbox_scripts(surface):
    for class_name in ["SimulationResult", "ForecastResult", "PredictionResult"]:
        assert "summary" not in surface["classes"][class_name]["attributes"]
        assert surface["excluded"][f"{class_name}.summary"]


def test_the_routes_cover_every_request_a_forecast_makes(api, transport, surface, monkeypatch):
    """The static routes against a real call: nothing the SDK sends is missing from the surface."""
    workspace_id, twin_id = "ws1", "tw1"
    twin_path = f"/api/v1/workspaces/{workspace_id}/digital-twins/{twin_id}"
    api.on("GET", "/api/v1/workspaces", {"data": [{"id": workspace_id, "name": "Retail"}]})
    api.on("GET", f"/api/v1/workspaces/{workspace_id}/digital-twins", {"data": [{"id": twin_id, "name": "Sales", "type": "temporal"}]})
    api.on("GET", f"{twin_path}/versions", {"data": [{"id": "v1", "createdAt": "2026-01-01"}]})
    api.on("GET", f"{twin_path}/versions/v1/variable-roles", {"data": {"sources": [], "targets": ["sales"]}})
    api.on("POST", f"/api/v1/workspaces/{workspace_id}/simulations", {"data": {"runId": "r1"}})
    api.on("GET", f"/api/v1/workspaces/{workspace_id}/simulations/r1", {"data": {"status": "completed"}})
    monkeypatch.setitem(rc._session, "transport", transport)

    rc.workspace("Retail").twin("Sales").forecast(horizon=4)

    declared = [
        *surface["functions"]["workspace"]["routes"],
        *surface["classes"]["Workspace"]["methods"]["twin"]["routes"],
        *surface["classes"]["Twin"]["methods"]["forecast"]["routes"],
    ]
    patterns = [(method, re.compile(re.sub(r"\{\w+\}", "[^/]+", "/api/v1" + path))) for method, path in declared]
    assert len(api.requests) == 6
    for request in api.requests:
        assert any(m == request.method and p.fullmatch(request.url.path) for m, p in patterns), request
