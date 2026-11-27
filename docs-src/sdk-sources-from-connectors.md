# Sources from connectors

Use a connector to browse remote data, mount a selected scope, refresh a stored table,
or keep a copy of a mounted file. Connector credentials stay in RootCause's secure
connection form.

```python
import rootcause as rc

rc.login()
ws = rc.workspace("Operations")
page = ws.browse_sources(view="organisation", search="warehouse")
print(page["entries"])
```

Source entries include their columns and, when directly linked, a `linkId` for moving
them between folders. Connector entries include their id, name, saved status and whether
they are mounted in this workspace. A saved status is not a fresh connectivity check.
Use `connector.test()` to check the connection now. Continue a listing with its `cursor`
and the same filters; a page without a cursor is complete.

## Mount a scope

```python
warehouse = ws.connectors["Warehouse"]
print(warehouse.browse(["sales"])["entries"])
print(warehouse.describe(["sales", "orders"]))
print(warehouse.estimate(include=[["sales"]], exclude=[["sales", "private"]]))

mounted = warehouse.mount(
    include=[["sales"]],
    exclude=[["sales", "private"]],
    command_id="operations-sales-mount-1",
)
print(mounted["include"])
```

A mount makes the selected remote tables available in place. Mounting the connector
again changes its scope. An empty include list reaches everything visible to the
connector, minus exclusions. In code mode, the host asks for confirmation before a
write. In an ordinary Python process, these SDK methods send the operation directly.

`command_id` identifies one intent: reuse it when retrying the same operation; choose
a new value for a new action. Scope changes, syncing, materialising and copying require
access to the affected workspace or table as well as the connector.

## Resync a connector table

```python
sales = ws.sources["Sales"]
run = warehouse.sync(sales.id, command_id="sales-refresh-2026-11-27")
print(run["pipelineRunId"])
```

The response identifies the background run. It does not mean the sync has finished.
Inspect that run in RootCause before reading the refreshed data. Pass
`accept_schema_change=True` only when you intend to accept the source's changed schema.
A live mounted database relation already reads the remote data at query time; sync is
for a connector table with a stored copy.

## Copy a mounted file

```python
lake = ws.connectors["Lake"]
file = ws.sources["sales.parquet"]
copy = lake.copy(file.id, command_id="sales-file-copy-1")
print(copy["copy"]["state"])
```

Later, read `lake.copy_state(file.id)`. The typed state is `none`, `copying`, `copied`
or `failed`. The response also says whether the copy keeps the original file bytes.
A completed copy keeps the same source id; it does not create a duplicate source.

## Materialise a selection

```python
selection = {"type": "S3", "bucket": "reports", "path": "sales.csv"}
print(lake.preview(selection, limit=5)["rows"])
run = lake.materialise(
    selection,
    name="Stored sales",
    command_id="sales-materialise-1",
)
print(run["pipelineRunId"])
```

Selections and results are generated from the platform's TypeSpec contracts in
`rootcause.connector_contracts`. `mode="replace"`, `"extend"` and `"resume"` name an
existing `table_id`; the default `"store"` creates a table from one relation or file.
Folder and prefix selections are refused by materialise; select an individual file. A preview is bounded and
must not be used as an aggregate over the full source.

## Register an API and supply credentials securely

```python
api = ws.register_connector(
    spec_url="https://api.example.com/openapi.json",
    name="Metrics",
)
print(api.credential_flow()["url"])
```

Replace the example URL with your API's OpenAPI, Swagger, Discovery, OData or CKAN
specification. For an API without a specification, pass a typed `catalog` instead:

```python
api = ws.register_connector(catalog={
    "specUrl": "",
    "title": "Metrics",
    "baseUrl": "https://api.example.com",
    "auth": {"authType": "bearer"},
    "endpoints": [{"operationId": "sales", "path": "/sales", "method": "GET"}],
})
print(api.credential_flow()["url"])
```

Open the returned platform-relative URL while signed in to your RootCause deployment.
Enter the secret in that connector's form, then call `api.test()`. Registration and
`credential_flow()` do not store a credential or prove that authentication works. Never
paste a token into a script, catalogue, notebook output or conversation.

Registration discovers the API catalogue. It does not automatically propose and
verify on-demand request bindings.

## Organise sources and remove a mount

```python
root = ws.browse_sources()
entry = next(item for item in root["entries"] if item["kind"] == "source" and item["name"] == "Sales")
ws.move_source({"action": "move", "workspaceId": ws.id, "linkId": entry["linkId"],
                "parentId": "destination-folder-link-id"})
current = ws.source_grants(entry["id"])
grants = list(current["accessRights"])
role_id = "analysts-role-id"
grants = [grant for grant in grants if not (grant["type"] == "role" and grant["id"] == role_id)]
grants.append({"type": "role", "id": role_id, "access": "read"})
ws.share_source({"targetId": current["id"], "accessRights": grants})
ws.set_ordering_columns([{"tableId": entry["id"], "column": "updated_at"}])
ws.unlink_sources([entry["id"]])
warehouse.unmount(command_id="operations-unmount-1")
```

`share_source` replaces the **entire** access-rights list. Passing just one grant
removes every other user and role grant; an empty list unshares the source. The
example reads the current source grants, modifies one role, then writes the complete
list. Re-read immediately before changing grants, and coordinate concurrent edits:
this read/modify/write sequence is not an atomic merge.

Use real folder and role ids from your workspace. The same typed move operation also
accepts `createFolder`, `renameFolder` and `rename` actions. Move takes a workspace link id;
sharing, ordering and unlink take source/table ids. Unlink removes the workspace link
while retaining the organisation's data. Unmount removes this workspace's mount; it
reports whether other workspaces still mount the connector. Removing the last mount
deletes its relation sources after dependency checks, requires full connector access
and `sources:delete` scope, and refuses when trained twins depend on them. Refusals retain their
registered error codes, and ordering reports successes and refusals per table.

## Updating existing connector scripts

Connector browse now uses `POST /api/v1/connectors/{connectorId}/browse` with a JSON
body. Older clients that send `GET` must update; there is no GET compatibility route.
`Workspace.add_connector(name, type)` now creates metadata only. Remove credential
keyword arguments and open `connector.credential_flow()["url"]` to configure the
connection securely.
