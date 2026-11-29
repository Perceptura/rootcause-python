# Sources, datasets and recipe versions

A source is the imported data. A dataset is a recipe over sources or other
datasets. Editing a recipe changes its draft; a build freezes a version with its
input receipts and preparation settings.

## Add a step and build it

```python
import rootcause as rc

ws = rc.workspace("Sales")
ds = ws.dataset("Orders")
draft = ds.draft()
last_step = draft["steps"][-1]["id"]
ds.add_step({
    "id": "first-100",
    "sourceId": last_step,
    "config": {"type": "LIMIT", "n": 100},
}, idempotency_key="orders-first-100")
result = ds.build(idempotency_key="orders-first-100-build")
```

For a recipe with no authored steps, use its source id as `sourceId`. Keep an
idempotency key for retries of the same command; use a new key for a different
edit. A build can return `version: "building"` and `jobId`. Read its progress
with `ds.build_job(result["jobId"])`; a pending answer is not a completed build.
In a sandboxed script the host asks for confirmation before a write.

## Create a dataset from a source

```python
source = ws.source("orders export")
inputs = [{"id": source.id, "type": "DATASET", "conceptIds": []}]
steps = [{"id": "sample", "sourceId": source.id,
          "config": {"type": "LIMIT", "n": 100}}]
checked = ws.check_dataset("Orders sample", inputs, steps)
saved = ws.create_dataset("Orders sample", inputs, steps,
                          idempotency_key="orders-sample-create")
sample = ws.dataset(saved["id"])
```

`check_dataset` checks the same definition without saving it. Creation assigns
identity and ownership on the server and returns the saved dataset document,
with its identifier in `id`. When selecting concepts, include exactly one
`conceptVersions` entry per `conceptId`, copied from a current read.
`ds.update_definition({"description": None, "anchorConceptId": None})` clears
those fields through the workspace dataset endpoint; it returns the refreshed
document. Existing organisation sources can be
linked into the workspace with `ws.link_sources([source_id])`. Check the result's
`adoptionFailed` flag: the links can succeed while ontology adoption fails.

## Create a dataset from concepts

```python
plan = ws.plan_dataset(["Sales"])                     # the anchors Sales allows
plan = ws.plan_dataset(["Sales"], anchors=[{"conceptId": "Date", "grain": "week"}, "Store"])
print(plan["shape"]["twinType"], plan["errors"])
built = ws.create_dataset_from_plan("Sales by store and week", plan)

monthly = ws.ontology.save_as_dataset(
    "Monthly revenue", 'SELECT time(month), sum("Revenue") GROUP BY time(month)')
```

`plan_dataset` is Quick build: it runs and saves nothing, and lists what the
outcomes can be analysed across, the dataset's shape and twin type, and any
problem with its fix. `create_dataset_from_plan` saves the planned spec, so the
dataset reopens in Quick build. `ontology.save_as_dataset` keeps any Anchor SQL
SELECT as a dataset that rebuilds from the statement. Both saves ask for
confirmation in a sandboxed script.

## Inspect and compare frozen versions

```python
page = ds.versions(limit=2)
newer = ds.version(page["items"][0]["_id"])
older = ds.version(page["items"][1]["_id"])
print(older["rowCount"], newer["rowCount"])
print(older["built"]["chain"]["authored"])
print(newer["built"]["chain"]["authored"])
rows = ds.read_rows(newer["_id"], ["amount"], limit=50)
```

This example requires two completed versions. Skip entries whose `state` is
`building` and follow `nextCursor` with `ds.versions(cursor=...)` if needed.
`read_rows` returns `nextOffset`; keep the same version id for later pages.
The frozen records also carry column definitions, input receipts, preparation
and digests for a more detailed comparison. `ds.holders(version_id)` lists
readers retaining a version, and `ds.check_stale(version_id)` checks freshness.

## Change preparation and settings

Read `ds.draft()["plan"]` to identify the step's origin, type and column. Its
override key is `<origin>:<type>:<column>`.

```python
ds.set_prep_override("default:IMPUTE_NULLS:amount", False)
ds.clear_prep_override("default:IMPUTE_NULLS:amount")
ds.update_settings({"followMySources": True})
ds.set_version_setting("downstream-recipe-id", {"mode": "stayOn", "versionId": "version-id"})
```

`update_settings` takes only the settings to change; omitted fields stay as
they are. The dataset handle supplies the recipe id, so leave it out of the patch.

Overrides affect later builds. `ds.trace_cells(version_id, ["amount"])` explains
prepared cells in a frozen version. `ds.prepare_rows(version_id, fingerprint,
rows)` applies that version's frozen preparation to supplied rows and preserves
row refusals. `archive`, `restore`, `keep_materialised` and
`stop_keeping_materialised` manage the recipe and its retained outputs.

## Query source and dataset rows

```python
result = ws.query_sql(f'SELECT COUNT(*) AS total FROM "{ds.id}"', [ds.id])
print(result["rows"])
print(result["pins"])
```

Name every table the statement reads in `table_ids`. The result includes the
versions read in `pins`. For concept-based queries, use
[Anchor SQL](sdk-ontology-queries.md).
