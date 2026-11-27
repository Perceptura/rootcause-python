# Background work and workspace discovery

Inspect work already in progress, find prepared data and previous conversations, and read current documentation.
Start by selecting a workspace:

```python
import rootcause as rc

rc.login()
ws = rc.workspace("Operations")
```

## Wait for a background run

Use the job ID returned by the operation that started the work, or find it in the recent jobs:

```python
jobs = ws.background_runs(active_only=True)
if jobs:
    outcome = ws.wait_for_background_run(jobs[0]["id"], timeout=300)
    print(outcome["status"], outcome.get("result"), outcome.get("error"))
```

The wait returns the terminal job, including failures and cancellations. It never repeats the operation that
started it. A `JobTimeoutError` means the wait expired; the job keeps running. `ws.background_run(job_id)` reads
once. `background_runs(entity_id=source_id)` narrows the list to one entity. Lists inspect the 200 most recent jobs.

## Cancel a background run

```python
jobs = ws.background_runs(active_only=True)
if jobs:
    job_id = jobs[0]["id"]
    receipt = ws.cancel_background_run(job_id)
    outcome = ws.wait_for_background_run(job_id, timeout=300)
    print(receipt["sourceQueryCancelled"], outcome["status"])
```

Cancellation requires `jobs:cancel` and workspace write access; sandbox scripts ask for confirmation. The receipt
acknowledges a request. Read the job to establish settlement. A null `sourceQueryCancelled` means the source's
outcome is unknown. Cancelling an already terminal job returns an API conflict. Use public pipeline job IDs,
including for application work; legacy application execution IDs are not accepted here.

## Find data and application dependencies

```python
for dataset in ws.search_datasets("revenue"):
    print(dataset["id"], dataset["name"], dataset.get("columns"))

suggestions = ws.recommended_views()
for suggestion in suggestions["recommendedViews"]:
    print(suggestion["datasetIds"], suggestion["joinType"], suggestion.get("reason"))

system = ws.describe_system()
print(system["nodes"], system["edges"], system["cycles"])
```

Search ranks visible datasets by name and description, returning only matches. An empty query lists newest
datasets first. Returned columns come from each dataset's completed stored version, or are empty when none
is available. Sources are available separately through `ws.sources`. Recommendations do not create datasets.
Check `concatTriage.triageUnavailable` before treating a recommended stack as checked for overlap.

## Revisit a conversation or read product docs

```python
matches = ws.search_conversations("revenue forecast")
if matches["data"]:
    print(ws.conversation(matches["data"][0]["id"])["messages"])

pages = ws.search_docs("causal discovery")
if pages:
    page = ws.documentation_page(pages[0]["pageId"])
    print(pages[0]["url"], page["markdown"], page["truncated"])
```

History searches inspect at most the latest 50 conversations. `exclude_session_id` omits a known current session.
Documentation pages return up to 12000 characters and state whether the page was truncated. Missing documentation
configuration or a provider failure raises an API error; it is not an empty successful search.

## Understand organisation usage

```python
print(rc.usage({"mode": "totals", "windowDays": 7}))
print(rc.usage({"mode": "cost", "windowDays": 7}))
events = rc.usage({"mode": "events", "actions": ["run.fail"], "limit": 20})
print(events["logs"])
```

Other modes are `topSpenders`, `security`, `reliability` and `timeSeries`. The typed `UsageQuery` also supports
workspace and actor filters, event time bounds and cursors, grouping and spender dimension. The response is
discriminated by `mode`. This read requires organisation-settings read access and an organisation-wide credential.
`windowDays` is 1–90 and `limit` is 1–200. It always reads the credential's organisation.

## Inspect an HTTP endpoint

Use a saved connector for authenticated requests; its broker keeps credentials outside your script:

```python
connector = ws.connectors["Orders API"]
sample = connector.test_endpoint({"type": "REST API", "path": "/orders"})
print(sample["body"], sample["candidates"])

catalog = connector.api_catalog()
if catalog:
    for endpoint in catalog.get("endpoints", []):
        if endpoint.get("method", "GET") == "GET":
            binding = connector.propose_request_binding(endpoint)
            if binding is not None:
                print(connector.verify_request_binding(endpoint, binding))
```

The proposal is a structural prefill, which can be edited and verified; it is not saved automatically. A public
API that needs no authentication can be sampled before registration with `rc.test_endpoint(base_url, config)`.
Probes accept the REST path, endpoint operation ID, non-secret path/query parameters, pagination, data accessor,
columnar flag, response mapping and binding. `headerParams` and stored import settings (schedules, sync state,
buffers, live queries and read adapters) are rejected by the SDK before transport and by the public API with 422.
Use the connector credential flow for authentication; never put credentials in the URL or parameter values.
The catalog may describe an authentication scheme and key name, but never returns credential values.

All probes are GET samples subject to the connector owner's origin policy, write scope and sandbox confirmation.
They cannot send custom headers or arbitrary HTTP methods. A saved connector's broker supplies authentication.
