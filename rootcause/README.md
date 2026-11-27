# SDK data operations

`workspace.py` owns workspace and source methods. Readings and document extraction call published public operations;
`_reading_types.py` contains the reachable TypeSpec request and response models as generated TypedDict values.
Regenerate it with `python scripts/generate_reading_types.py PLATFORM/contracts/dist/openapi.json`, then run
`scripts/generate_sandbox_surface.py` to update the sandbox manifest and stub. No package version or CI change is
part of this addition.

Extraction methods take the generated public request body. The workspace supplies its id in the URL;
the request holds only extraction settings. Request bodies and responses are generated separately when
path fields must be removed, so publishing a body never changes a result's shape.

## Decisions

| Rule | Why, including the rejected alternative | Date | Decider |
|---|---|---|---|
| Generate reading and document value types from TypeSpec's OpenAPI graph. | Hand-maintained dict schemas drift and make public docstrings and sandbox signatures disagree. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Return value objects, not SDK handles, for previews, suggestions and write receipts. | Registering a TypedDict as an opaque sandbox handle would prevent scripts inspecting its rows and revision. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Mark apply, redetect, table creation, extraction and append as writes in the generated surface. | Treating all POST requests as reads or excluding these methods would bypass confirmation or leave tool-only capabilities. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Annotate extraction methods with the generated public body, excluding URL parameters. | The old internal model is not emitted by the public operation graph; a compatibility alias would hide that mismatch and requiring a second workspace id would contradict the public API. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Send reading and document bodies through `Transport.request(json_body=...)` and return its result under the generated annotation. | The transport already owns serialization and API errors. An HTTP-client `json` keyword is unsupported; adding an alias or casting the response would obscure that boundary. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Preserve each document suggestion failure's registry code and status; unclassified jobs are `internal_error` (500) and timeouts are `query_timeout` (422). | Mapping every job failure to retryable `upstream_failed` (503) restarted permanent failures. This supersedes the blanket 503 rule; genuine classified transient failures retain transport policy. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Read workbook formula findings from detection's generated `formulaFindings` field. | A client-side collector included stacked and non-workbook proposals and drifted from the Extract dialog; the Rust detector now owns the answer for every caller. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
