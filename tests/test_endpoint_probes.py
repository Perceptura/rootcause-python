import pytest

import rootcause as rc
from rootcause._public_types import RestApiProbeConfig
from rootcause.errors import InvalidArgumentError
from rootcause.workspace import Connector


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


@pytest.mark.parametrize("saved", [True, False])
@pytest.mark.parametrize("field,value", [
    ("headerParams", {"Authorization": "Bearer test-only-secret"}),
    ("scheduledBy", "user"), ("lastSynced", "2026-11-27T00:00:00Z"),
    ("status", "active"), ("errorDetail", {}), ("pausedAt", "2026-11-27T00:00:00Z"),
    ("syncFrequency", "daily"), ("cron", "0 0 * * *"), ("bufferEnabled", True),
    ("bufferType", "rows"), ("bufferSize", 10), ("liveQuery", {}), ("readAdapter", {}),
    ("incremental", {}), ("connectorId", "another-connector"),
])
def test_probe_rejects_nonpublic_fields_before_transport(api, transport, monkeypatch, saved, field, value):
    monkeypatch.setattr(rc, "_transport", lambda: transport)
    config = {"type": "REST API", "path": "/items", field: value}
    with pytest.raises(InvalidArgumentError) as refused:
        if saved:
            Connector(transport, "ws", {"id": "c1"}).test_endpoint(config)
        else:
            rc.test_endpoint("https://example.test", config)
    assert "test-only-secret" not in str(refused.value)
    assert api.requests == []


def test_probe_type_contains_only_public_selection_fields():
    assert set(RestApiProbeConfig.__annotations__) == {
        "type", "path", "endpointOperationId", "pathParams", "queryParams",
        "pagination", "dataAccessor", "columnar", "responseMapping", "binding",
    }
