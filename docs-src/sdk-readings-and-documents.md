# Readings, Excel and document extraction

Use a source's reading to fix how an uploaded file becomes rows. Detection and previews are reads. Applying a
reading, redetecting a file, creating workbook tables, extracting documents and appending documents are writes;
in code mode, the host asks for confirmation before those operations. Outside code mode, SDK writes execute
immediately without a confirmation prompt.

## Fix how a CSV was read

This example makes the first row data rather than a header. Begin with the complete saved override state so the
change preserves unrelated settings. Preview it before applying against the revision you read.

```python
import rootcause as rc

ws = rc.workspace("Operations")
source = ws.sources["daily sales"]
view = source.get_reading()
state = view["state"]
state["region"] = {**(state.get("region") or {}), "headerRows": 0}
preview = source.preview_reading(state)
print(preview)
changed = source.apply_reading(state, expected_revision=view["reading"]["revision"])
print(changed["ordinal"], changed["status"], changed["findings"])
```

For a delimiter change, set `state["decode"] = {**(state.get("decode") or {}), "kind": "delimited", "delimiter": ";"}`.
Preview and apply take the entire state. Leaving a field out makes it follow detection again; an empty
`{"columns": []}` resets all overrides. If another caller changes the reading first, the server refuses the stale
revision. Read again and preview over that state before retrying.

## Split an Excel workbook into tables

A workbook keeps its file whole. Detect table proposals, inspect their findings and preview their rows, then
create only the tables you want. Creation succeeds for every requested table or creates none.

```python
book = ws.sources["monthly workbook"]
proposals = book.detect_tables()["readings"]
proposal = proposals[0]
print(book.preview_table(proposal))
created = book.create_tables([{"name": proposal["name"], "proposal": proposal}])
print(created["tables"])
print(book.document_tables())
print(book.inspect_workbook_formulas())
```

When working with a selected file version, pass its ID as `document_version_id` to detection, proposal preview and
creation. Each creation item may also include `overrides` to correct a proposal without changing what detection
found. The document-table list contains only tables you can read in this workspace. Formula inspection reads the
engine's shared `formulaFindings` answer, including sheets without detected tables and counting each finding
once even when detection proposes stacked tables. It checks a limited
formula subset; an empty result does not certify every formula. Uncached cells are gaps to investigate.

## Redetect after a file changed

Read the table, inspect any refused finding, and choose the kept file version you intend to use. The version ID
comes from that finding's `documentVersionId` or the selected entry in `get_reading()["files"]`.

```python
table = ws.sources["daily sales"]
view = table.get_reading()
file_version = view["files"][-1]["versionId"]
print(table.detect_tables(document_version_id=file_version))
changed = table.redetect_reading(file_version, expected_revision=view["reading"]["revision"])
```

Redetection replaces the baseline: decode, region and layout follow the new detection. Column overrides follow
their matches, and unmatched ones become findings. Use `apply_reading` to adjust complete saved override state.

## Turn documents into structured data

Use document IDs from this workspace. `auto_tables` extracts existing table rows, `schema` creates one row per
document, and `entities` creates rows for repeated mentions. Suggesters return typed columns or entity types with
corpus evidence. Preserve examples and category values when passing a suggestion onward.
Both extraction methods accept the same generated public body type. It requires `datasetIds` and
`extractionMode`; the workspace id comes from `ws` and is carried in the request URL.

```python
document_ids = ["invoice-document-id"]
print(ws.detect_document_tables(document_ids))
suggestion = ws.suggest_document_schema(document_ids)
request = {"datasetIds": document_ids, "extractionMode": "schema", "columns": suggestion["columns"]}
print(ws.preview_document_extraction(request))
started = ws.documents_to_dataset(request)
print(started.get("runId"), started["datasetIds"])
```

For repeated items, use `ws.suggest_document_entity_types(document_ids)` and pass its `entityTypes` with
`extractionMode="entities"`. Preview always samples without writing; `documents_to_dataset` always submits a write.
A returned `runId` means the work was accepted, not that its rows are ready. Check completion in the platform's
background runs and read the resulting tables before using them. Suggestions have a bounded request duration and
can return a coded timeout.

## Add documents to an existing extraction

Reuse its saved recipe so existing rows and review decisions stay intact. The target is the extracted table or
its document set. Already-covered documents are skipped.

```python
appended = ws.append_documents_to_extraction("extracted-table-id", ["new-document-id"])
print(appended["appendedDocumentCount"], appended["skippedCount"], appended.get("runId"))
```

The workspace, documents and target must be accessible to your credential. Reads need `datasets:read`; writes
need `datasets:write` and the corresponding workspace, table or document-set grants.

API refusals raise `rootcause.errors.RootCauseApiError`, as for other SDK calls. Its `status` is the HTTP status,
and `body` retains the server's problem response, including its registry `code`. For a stale reading revision,
read and preview the latest state before applying again; for missing access, update the credential's grants.
Document suggestions report `query_timeout` with status 422 when their request limit expires; the transport
does not retry that response. Failed jobs preserve their classified registry code and HTTP status. A rejected
request or missing document is not retried; an unclassified failure is `internal_error` (500), also not retried.
The transport retries 429, 502, 503 and 504, waiting at most 15 seconds in all for one request; a `Retry-After` that
would take it longer is not waited out, and a 429 then raises `rootcause.errors.RateLimitedError`, whose `retry_after`
is the seconds the platform asked for. Completed job failures carry no
`Retry-After` advice. Internal error text and cancellation details are not exposed.
