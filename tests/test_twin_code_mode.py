"""Public twin operations used by a code-mode script, over the fake API."""

import pytest

from rootcause.errors import (
    InvalidArgumentError,
    MalformedResponseError,
    RootCauseApiError,
)
from rootcause.results import ScoreResult, SimulationResult
from rootcause.twin import Group, Twin
from rootcause.workspace import Workspace


def test_list_twins_walks_every_page(api, transport):
    def page(request):
        import httpx
        if request.url.params.get("cursor") == "next":
            return httpx.Response(200, json={"data": [{"id": "b", "name": "B"}], "pagination": {"hasMore": False}})
        return httpx.Response(200, json={"data": [{"id": "a", "name": "A"}], "pagination": {"hasMore": True, "cursor": "next"}})
    api.on("GET", "/api/v1/workspaces/ws/digital-twins", page)
    workspace = Workspace(transport, {"id": "ws"})
    twins = workspace.list_twins()
    assert [twin.id for twin in twins] == ["a", "b"]
    assert all(isinstance(twin, Twin) for twin in twins)
    assert [twin.id for twin in workspace.twins] == [twin.id for twin in twins]
    assert workspace.twin("B").id == "b"


def test_twin_at_a_version_reads_that_version_and_without_one_the_current(api, transport):
    api.on("GET", "/api/v1/workspaces/ws/digital-twins", {"data": [{"id": "a", "name": "A"}], "pagination": {"hasMore": False}})
    api.on("GET", "/api/v1/workspaces/ws/digital-twins/a/versions/v1", {"data": {"id": "v1"}})
    workspace = Workspace(transport, {"id": "ws"})
    assert workspace.twin("A", version_id="v1").version_id == "v1"
    assert not any(request.url.path.endswith("/versions/v1") for request in api.requests[:1])
    assert workspace.twin("A").doc["id"] == "a"
    assert sum(request.url.path.endswith("/versions/v1") for request in api.requests) == 1


def test_score_prediction_keeps_selection_and_returns_score_handle(api, transport):
    api.on("POST", "/api/v1/workspaces/ws/digital-twins/twin/versions/version/score", {"data": {"runId": "score"}}, status=202)
    api.on("GET", "/api/v1/workspaces/ws/simulations/score", {"data": {"status": "completed"}})
    twin = Twin(transport, "ws", {"id": "twin"}, {"id": "version"})
    result = twin.score_prediction("prediction", [{"variable": "renewed", "value": True}], from_rows=[0, 2], below=0.7)
    assert isinstance(result, ScoreResult)
    body = api.body_of("POST", "/score")
    assert body["fromRunId"] == "prediction"
    assert body["fromRows"] == [0, 2]
    assert body["below"] == 0.7
    assert "rows" not in body


def test_summary_keeps_the_existing_endpoint_and_caches_its_answer(api, transport):
    api.on("GET", "/api/v1/workspaces/ws/simulations/run", {"data": {"id": "run", "status": "completed", "resultsSummary": {"summary": "Revenue rose."}}})
    api.on("GET", "/api/v1/workspaces/ws/simulations/run/summary", {"data": {"narrative": "Endpoint narrative."}})
    result = Workspace(transport, {"id": "ws"}).simulation("run")
    assert isinstance(result, SimulationResult)
    assert result.run["resultsSummary"]["summary"] == "Revenue rose."
    assert result.summary == "Endpoint narrative."
    assert result.summary == "Endpoint narrative."
    assert [request.url.path for request in api.requests] == [
        "/api/v1/workspaces/ws/simulations/run",
        "/api/v1/workspaces/ws/simulations/run/summary",
    ]


def test_search_simulations_pages_and_preserves_filters(api, transport):
    import httpx

    def page(request):
        assert request.url.params["digitalTwinId"] == "twin"
        assert request.url.params["scenarioType"] == "prediction"
        assert request.url.params["status"] == "completed"
        if request.url.params.get("cursor") == "next":
            return httpx.Response(200, json={"data": [{"id": "b"}], "pagination": {"hasMore": False}})
        return httpx.Response(200, json={"data": [{"id": "a"}], "pagination": {"hasMore": True, "cursor": "next"}})

    api.on("GET", "/api/v1/workspaces/ws/simulations", page)
    results = Workspace(transport, {"id": "ws"}).list_simulations(twin_id="twin", scenario_type="prediction", status="completed")
    assert [result.run_id for result in results] == ["a", "b"]


def test_open_scored_rows_returns_existing_paged_result(api, transport):
    api.on("GET", "/api/v1/workspaces/ws/simulations/run/score", {"data": {"digest": {"rowCount": 2}, "rows": []}})
    result = Workspace(transport, {"id": "ws"}).scored_rows("run")
    assert isinstance(result, ScoreResult)
    assert result.digest["rowCount"] == 2


def test_missing_summary_endpoint_preserves_its_error(api, transport):
    api.on("GET", "/api/v1/workspaces/ws/simulations/run", {"data": {"id": "run"}})
    with pytest.raises(RootCauseApiError):
        _ = Workspace(transport, {"id": "ws"}).simulation("run").summary
    assert api.requests[-1].url.path == "/api/v1/workspaces/ws/simulations/run/summary"


def test_only_group_deletion_accepts_the_public_reference_override(api, transport):
    import httpx

    def deleted(request):
        assert request.url.params["force"] == "true"
        return httpx.Response(204)

    api.on("DELETE", "/api/v1/workspaces/ws/digital-twins/twin", lambda request: httpx.Response(204))
    api.on("DELETE", "/api/v1/workspaces/ws/digital-twins/twin/environment-groups/group", deleted)
    twin = Twin(transport, "ws", {"id": "twin"})
    Group(twin, {"id": "group", "name": "Group"}).delete(force=True)
    with pytest.raises(TypeError):
        twin.delete(force=True)
    twin.delete()
    assert not api.requests[-1].url.params


def test_prediction_with_public_roles_keeps_explicit_targets(api, transport):
    api.on("GET", "/api/v1/workspaces/ws/digital-twins/twin/versions/version/variable-roles", {"data": {"sources": ["tenure"], "targets": ["Churn"]}})
    api.on("POST", "/api/v1/workspaces/ws/simulations", {"data": {"runId": "prediction"}}, status=202)
    api.on("GET", "/api/v1/workspaces/ws/simulations/prediction", {"data": {"status": "completed"}})
    twin = Twin(transport, "ws", {"id": "twin", "type": "static"}, {"id": "version"})
    twin.predict([{"tenure": 3}], targets=["Churn"])
    assert all("variable-roles" not in str(request.url) for request in api.requests)
    assert api.body_of("POST", "/simulations")["scenario"]["targetVars"] == ["Churn"]


@pytest.mark.parametrize("kind", ["static", "temporal"])
@pytest.mark.parametrize(
    ("roles", "targets"),
    [
        ({"sources": ["tenure"], "targets": ["Churn", "revenue", "profit"]}, ["Churn", "revenue", "profit"]),
        ({"sources": [], "targets": ["revenue", "Churn"]}, ["revenue", "Churn"]),
        ({"targets": ["Churn"]}, ["Churn"]),
    ],
)
def test_scenarios_infer_all_targets_from_version_roles(api, transport, kind, roles, targets):
    api.on("GET", "/api/v1/workspaces/ws/digital-twins/twin/versions/version/variable-roles", {"data": roles})
    api.on("POST", "/api/v1/workspaces/ws/simulations", {"data": {"runId": "run"}}, status=202)
    api.on("GET", "/api/v1/workspaces/ws/simulations/run", {"data": {"status": "completed"}})
    twin = Twin(transport, "ws", {"id": "twin", "type": kind}, {"id": "version"})

    if kind == "static":
        twin.predict([{"tenure": 3}])
    else:
        twin.forecast(horizon=4)

    assert api.body_of("POST", "/simulations")["scenario"]["targetVars"] == targets


@pytest.mark.parametrize("kind", ["static", "temporal"])
@pytest.mark.parametrize(
    "roles",
    [
        None,
        [],
        {},
        {"sources": ["tenure"]},
        {"sources": ["tenure"], "targets": []},
        {"targets": ["Churn", 1]},
        {"targets": ["Churn", ""]},
        {"targets": "Churn"},
        {"Churn": "target", "tenure": "input"},
    ],
)
def test_unusable_roles_refuse_before_submitting_a_simulation(api, transport, kind, roles):
    path = "/api/v1/workspaces/ws/digital-twins/twin/versions/version/variable-roles"
    api.on("GET", path, {"data": roles})
    twin = Twin(transport, "ws", {"id": "twin", "type": kind}, {"id": "version"})

    with pytest.raises(InvalidArgumentError, match=r"Could not infer target variables.*pass targets=\[\.\.\.\]"):
        if kind == "static":
            twin.predict([{"tenure": 3}])
        else:
            twin.forecast(horizon=4)

    assert [(request.method, request.url.path) for request in api.requests] == [("GET", path)]


@pytest.mark.parametrize("kind", ["twins", "simulations"])
@pytest.mark.parametrize("cursors", [[None], ["same", "same"], ["first", "second", "first"]])
def test_lists_refuse_missing_or_repeated_cursors(api, transport, kind, cursors):
    import httpx

    replies = iter(cursors)

    def page(request):
        return httpx.Response(200, json={"data": [], "pagination": {"hasMore": True, "cursor": next(replies)}})

    path = "digital-twins" if kind == "twins" else "simulations"
    api.on("GET", f"/api/v1/workspaces/ws/{path}", page)
    workspace = Workspace(transport, {"id": "ws"})
    with pytest.raises(MalformedResponseError, match="pagination cursor"):
        workspace.list_twins() if kind == "twins" else workspace.list_simulations()
    assert len(api.requests) == len(cursors)
