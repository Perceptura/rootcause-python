import rootcause as rc
from rootcause.workspace import Workspace


def test_workspace_discovery_reads(api, transport):
    ws = Workspace(transport, {"id": "w", "name": "Work"})
    api.on("GET", "/api/v1/workspaces/w/datasets/search", {"data": [{"id": "d", "name": "Orders", "sourceCount": 1, "operationCount": 0}]})
    assert ws.search_datasets("orders")[0]["id"] == "d"
    assert api.requests[-1].url.params["query"] == "orders"
    recommendations = {"workspaceId": "w", "totalDatasets": 0, "recommendedViews": [], "unconnectedDatasetIds": []}
    api.on("GET", "/api/v1/workspaces/w/datasets/recommended", {"data": recommendations})
    assert ws.recommended_views() == recommendations
    system = {"workspaceId": "w", "nodes": [], "edges": [], "cycles": []}
    api.on("GET", "/api/v1/workspaces/w/system", system)
    assert ws.describe_system() == system


def test_history_and_docs_keep_identifiers(api, transport, monkeypatch):
    monkeypatch.setattr(rc, "_transport", lambda: transport)
    ws = Workspace(transport, {"id": "w"})
    api.on("GET", "/api/v1/workspaces/w/conversations", {"data": [{"id": "s"}], "searched": 1})
    assert ws.search_conversations("forecast", exclude_session_id="current")["data"][0]["id"] == "s"
    assert api.requests[-1].url.params["excludeSessionId"] == "current"
    api.on("GET", "/api/v1/workspaces/w/conversations/s", {"id": "s", "messages": []})
    assert ws.conversation("s")["id"] == "s"
    api.on("GET", "/api/v1/workspaces/w/documentation/search", {"data": [{"pageId": "p"}]})
    assert ws.search_docs("training")[0]["pageId"] == "p"
    api.on("GET", "/api/v1/workspaces/w/documentation/p", {"pageId": "p", "markdown": "Training", "truncated": False})
    assert ws.documentation_page("p")["markdown"] == "Training"


def test_usage_query_retains_filters_and_is_not_retried(api, transport, monkeypatch):
    monkeypatch.setattr(rc, "_transport", lambda: transport)
    api.on("POST", "/api/v1/usage/query", {"mode": "events", "logs": [], "totalCount": 0, "nextCursor": None})
    query = {"mode": "events", "windowDays": 7, "actions": ["run.fail"], "workspaceIds": ["w"]}
    assert rc.usage(query)["mode"] == "events"
    assert api.body_of("POST", "/usage/query") == query
    assert len(api.requests) == 1
