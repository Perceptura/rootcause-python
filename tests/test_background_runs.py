import httpx
import pytest

from rootcause.workspace import Workspace
from rootcause.errors import RootCauseApiError


def test_background_runs_preserves_filters(api, transport):
    api.on("GET", "/api/v1/workspaces/ws/jobs", {"data": [{"id": "r1", "status": "running"}]})
    runs = Workspace(transport, {"id": "ws"}).background_runs(entity_id="source", active_only=True, limit=5)
    assert runs[0]["id"] == "r1"
    assert dict(api.requests[-1].url.params) == {"entityId": "source", "activeOnly": "true", "limit": "5"}


@pytest.mark.parametrize("status", ["completed", "failed", "cancelled"])
def test_wait_returns_each_terminal_outcome_without_restarting(api, transport, monkeypatch, status):
    replies = iter([{"id": "r1", "status": "running"}, {"id": "r1", "status": status, "result": {"rows": 7}}])
    api.on("GET", "/api/v1/workspaces/ws/jobs/r1", lambda request: httpx.Response(200, json={"data": next(replies)}))
    monkeypatch.setattr("rootcause._http.time.sleep", lambda _: None)
    run = Workspace(transport, {"id": "ws"}).wait_for_background_run("r1", timeout=10)
    assert run["status"] == status
    assert run["result"] == {"rows": 7}
    assert [r.method for r in api.requests] == ["GET", "GET"]


def test_cancel_is_a_single_write_and_preserves_source_outcome(api, transport):
    api.on("POST", "/api/v1/workspaces/ws/jobs/r1/cancel", {"data": {"jobId": "r1", "status": "cancelled", "sourceQueryCancelled": None}})
    result = Workspace(transport, {"id": "ws"}).cancel_background_run("r1")
    assert result["sourceQueryCancelled"] is None
    assert len(api.requests) == 1


def test_out_of_scope_run_is_not_polled_after_not_found(api, transport):
    api.on("GET", "/api/v1/workspaces/ws/jobs/foreign", {"status": 404, "code": "not_found"}, status=404)
    with pytest.raises(RootCauseApiError):
        Workspace(transport, {"id": "ws"}).background_run("foreign")
    assert len(api.requests) == 1


def test_background_wait_requires_positive_finite_timeout(api, transport):
    for timeout in (0, -1, float("inf"), float("nan")):
        with pytest.raises(ValueError):
            Workspace(transport, {"id": "ws"}).wait_for_background_run("r1", timeout=timeout)
    assert not api.requests


def test_wait_does_not_treat_a_missing_existing_run_as_a_pending_submission(api, transport):
    api.on("GET", "/api/v1/workspaces/ws/jobs/foreign", {"status": 404, "code": "not_found"}, status=404)
    with pytest.raises(RootCauseApiError):
        Workspace(transport, {"id": "ws"}).wait_for_background_run("foreign", timeout=0.1)
    assert len(api.requests) == 1
