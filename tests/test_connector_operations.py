"""Public connector operations preserve scope, command identity and typed results."""

import json
from importlib.resources import files

import pytest

from rootcause.workspace import Connector, Workspace


def connector(transport):
    return Connector(transport, "ws1", {"id": "c1", "name": "Warehouse"})


def test_catalogue_pagination(api, transport):
    api.on("POST", "/api/v1/connectors/c1/browse", {"data": {"entries": [{"name": "orders", "kind": "relation"}], "cursor": "next"}})
    result = connector(transport).browse(["sales"], cursor="page", limit=2)
    assert result["cursor"] == "next"
    assert api.body_of("POST", "/browse") == {"at": ["sales"], "cursor": "page", "limit": 2}


@pytest.mark.parametrize("method,path,kwargs,body,result", [
    ("mount", "mount", {"include": [["sales"]], "exclude": [["sales", "private"]], "command_id": "mount-1"}, {"workspaceId": "ws1", "include": [["sales"]], "exclude": [["sales", "private"]], "commandId": "mount-1"}, {"connectorId": "c1", "workspaceId": "ws1", "include": [["sales"]], "exclude": [["sales", "private"]], "estimate": {}}),
    ("unmount", "unmount", {"command_id": "unmount-1"}, {"workspaceId": "ws1", "commandId": "unmount-1"}, {"wasMounted": True, "stillMounted": False}),
    ("sync", "sync", {"table_id": "table-1", "command_id": "sync-1", "accept_schema_change": True}, {"tableId": "table-1", "commandId": "sync-1", "acceptSchemaChange": True}, {"pipelineRunId": "run-1", "operation": "sync", "tableId": "table-1"}),
    ("copy", "copies", {"table_id": "file-1", "command_id": "copy-1"}, {"tableId": "file-1", "commandId": "copy-1"}, {"tableId": "file-1", "offer": {"prompt": "menu", "keepsOriginal": True}, "copy": {"state": "copying", "done": 0}, "pipelineRunId": "run-1"}),
])
def test_commands_return_without_polling_and_keep_retry_identity(api, transport, method, path, kwargs, body, result):
    api.on("POST", f"/api/v1/connectors/c1/{path}", {"data": result})
    assert getattr(connector(transport), method)(**kwargs) == result
    assert api.body_of("POST", f"/{path}") == body
    assert len(api.requests) == 1


def test_materialise_uses_typed_selection_and_target(api, transport):
    result = {"pipelineRunId": "run-1", "operation": "materialise", "tableId": "table-1"}
    api.on("POST", "/api/v1/connectors/c1/materialise", {"data": result})
    selection = {"type": "S3", "bucket": "reports", "path": "sales.csv"}
    assert connector(transport).materialise(selection, name="Sales", command_id="store-1") == result
    assert api.body_of("POST", "/materialise") == {"workspaceId": "ws1", "commandId": "store-1", "selection": selection, "mode": "store", "name": "Sales"}


def test_source_commands_never_accept_an_actor_or_tenant(api, transport):
    ws = Workspace(transport, {"id": "ws1"})
    api.on("POST", "/api/v1/sources/commands/move", {"data": {"id": "link1"}})
    ws.move_source({"action": "move", "workspaceId": ws.id, "linkId": "link1", "parentId": "folder1"})
    assert api.body_of("POST", "/move") == {"action": "move", "workspaceId": "ws1", "linkId": "link1", "parentId": "folder1"}
    api.on("POST", "/api/v1/sources/commands/unlink", {"data": {"unlinked": 1, "removedLinkIds": ["link1"]}})
    assert ws.unlink_sources(["table1"])["unlinked"] == 1
    assert api.body_of("POST", "/unlink") == {"workspaceId": "ws1", "sourceIds": ["table1"]}


@pytest.mark.parametrize("command", [
    {"action": "createFolder", "workspaceId": "ws1", "name": "Reports"},
    {"action": "renameFolder", "workspaceId": "ws1", "linkId": "folder1", "name": "Reports"},
    {"action": "rename", "targetId": "table1", "name": "Sales", "description": "Monthly sales"},
])
def test_move_supports_every_published_source_action(api, transport, command):
    api.on("POST", "/api/v1/sources/commands/move", {"data": {"id": "changed1"}})
    assert Workspace(transport, {"id": "ws1"}).move_source(command) == {"id": "changed1"}
    assert api.body_of("POST", "/move") == command


def test_sandbox_exposes_connector_writes_for_confirmation_and_reads_as_values():
    surface = json.loads(files("rootcause.sandbox").joinpath("surface.json").read_text())
    methods = surface["classes"]["Connector"]["methods"]
    for name in ["mount", "unmount", "sync", "materialise", "copy"]:
        assert methods[name]["mutates"] is True
        assert methods[name]["routes"]
    for name in ["browse", "estimate", "describe", "copy_state"]:
        assert methods[name]["mutates"] is False
        assert methods[name]["sandbox_return"] == "value"


def test_registration_and_credential_flow_keep_secrets_out_of_the_script(api, transport):
    flow = {"connectorId": "new1", "url": "/org1/connectors/new1"}
    api.on("POST", "/api/v1/connectors/registrations/register", {"data": {"connectorId": "new1", "name": "Catalogue name", "authType": "bearer", "endpoints": ["sales"], "credentialFlow": flow}})
    ws = Workspace(transport, {"id": "ws1"})
    registered = ws.register_connector(spec_url="https://metrics.example.test/openapi.json", name="Metrics")
    assert registered.id == "new1"
    assert registered.name == "Catalogue name"
    assert api.body_of("POST", "/register") == {"workspaceId": "ws1", "specUrl": "https://metrics.example.test/openapi.json", "name": "Metrics"}
    api.on("POST", "/api/v1/connectors/new1/credential-flow", {"data": flow})
    assert registered.credential_flow() == flow
    with pytest.raises(TypeError):
        ws.register_connector(spec_url="https://metrics.example.test/openapi.json", token="must-never-be-accepted")


def test_workspace_catalogue_preserves_pagination_and_hierarchy(api, transport):
    page = {"entries": [{"kind": "source", "id": "t1", "name": "Sales", "columns": ["revenue"], "linkId": "link1"}], "cursor": "next"}
    api.on("POST", "/api/v1/connectors/catalogue/browse", {"data": page})
    ws = Workspace(transport, {"id": "ws1"})
    assert ws.browse_sources(parent_id="folder1", search="Sales", cursor="page", limit=2) == page
    assert api.body_of("POST", "/browse") == {"workspaceId": "ws1", "view": "workspace", "parentId": "folder1", "search": "Sales", "cursor": "page", "limit": 2}


def test_registration_uses_server_name_when_omitted(api, transport):
    api.on("POST", "/api/v1/connectors/registrations/register", {"data": {"connectorId": "new1", "name": "Metrics", "authType": "none", "endpoints": [], "credentialFlow": {"connectorId": "new1", "url": "/org1/connectors/new1"}}})
    registered = Workspace(transport, {"id": "ws1"}).register_connector(spec_url="https://metrics.example.test/openapi.json")
    assert registered.name == "Metrics"


def test_add_connector_refuses_credentials_before_transport(api, transport):
    ws = Workspace(transport, {"id": "ws1"})
    with pytest.raises(TypeError):
        ws.add_connector("Warehouse", "PostgreSQL", password="synthetic-secret")
    assert api.requests == []


def test_add_connector_exclusion_is_the_credential_rule():
    surface = json.loads(files("rootcause.sandbox").joinpath("surface.json").read_text())
    assert "credential" in str(surface["excluded"]["Workspace.add_connector"]).lower()


def test_read_modify_write_sharing_keeps_existing_user_grants(api, transport):
    ws = Workspace(transport, {"id": "ws1"})
    original = {"id": "t1", "accessRights": [{"type": "user", "id": "u2", "access": "write"}]}
    api.on("GET", "/api/v1/sources/commands/share/t1", {"data": original})
    shared = ws.source_grants("t1")
    grants = list(shared["accessRights"])
    grants.append({"type": "role", "id": "analysts", "access": "read"})
    api.on("POST", "/api/v1/sources/commands/share", {"data": {"id": "t1", "accessRights": grants}})
    ws.share_source({"targetId": shared["id"], "accessRights": grants})
    assert api.body_of("POST", "/share")["accessRights"] == [
        {"type": "user", "id": "u2", "access": "write"},
        {"type": "role", "id": "analysts", "access": "read"},
    ]
