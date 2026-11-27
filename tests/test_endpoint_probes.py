from rootcause.workspace import Connector
import rootcause as rc


def test_saved_catalog_is_a_read(api, transport):
    catalog = {"specUrl": "https://example.test/spec.json", "endpoints": [{"operationId": "items", "method": "GET", "path": "/items", "parameters": []}]}
    api.on("GET", "/api/v1/connectors/c1/catalog", {"catalog": catalog})
    assert Connector(transport, "ws", {"id": "c1"}).api_catalog() == catalog
    assert len(api.requests) == 1


def test_endpoint_probe_uses_saved_connector(api, transport):
    api.on("POST", "/api/v1/connectors/c1/extensions", {"name": "responseSample", "sample": {"body": "[]", "contentType": "application/json", "candidates": []}})
    connector = Connector(transport, "ws", {"id": "c1"})
    result = connector.test_endpoint({"type": "REST API", "path": "/items"})
    assert result["body"] == "[]"
    assert api.body_of("POST", "/extensions") == {"extension": {"name": "responseSample", "config": {"type": "REST API", "path": "/items", "connectorId": "c1"}}}


def test_propose_binding_does_not_persist_it(api, transport):
    api.on("POST", "/api/v1/connectors/c1/extensions", {"name": "requestBindingPrefill", "binding": None})
    endpoint = {"operationId": "items", "method": "GET", "path": "/items", "parameters": []}
    assert Connector(transport, "ws", {"id": "c1"}).propose_request_binding(endpoint) is None
    assert api.body_of("POST", "/extensions")["extension"] == {"name": "requestBindingPrefill", "endpoint": endpoint}
    assert len(api.requests) == 1


def test_verify_binding_returns_the_real_api_receipt(api, transport):
    receipt = {"ok": True, "level": "strong", "checks": []}
    api.on("POST", "/api/v1/connectors/c1/extensions", {"name": "requestBindingVerify", "verification": receipt})
    endpoint = {"operationId": "items", "method": "GET", "path": "/items", "parameters": []}
    assert Connector(transport, "ws", {"id": "c1"}).verify_request_binding(endpoint, {}) == receipt
    assert api.body_of("POST", "/extensions")["extension"]["name"] == "requestBindingVerify"


def test_anonymous_probe_has_no_saved_connection(api, transport, monkeypatch):
    monkeypatch.setattr(rc, "_transport", lambda: transport)
    api.on("POST", "/api/v1/connectors/drafts/extensions", {"name": "responseSample", "sample": {"body": "[]", "contentType": "application/json", "candidates": []}})
    rc.test_endpoint("https://example.test", {"type": "REST API", "path": "/items"})
    body = api.body_of("POST", "/drafts/extensions")
    assert body["draft"] == {"type": "REST API", "settings": {"url": "https://example.test"}}
    assert body["extension"]["config"]["connectorId"] == ""
