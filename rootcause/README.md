# Public SDK

`Workspace`, `Source`, `Dataset`, `Twin`, `EnvSubset`, `Group` and the result objects are handles over the public REST API. Recipe requests and results use types generated from the platform's TypeSpec OpenAPI output. Their annotations and docstrings feed the reference docs and the sandbox surface, which is generated from these methods and their routes. Stored runs and outputs keep their existing handles. The SDK does not reimplement the causal engine.

Target inference answers one question: which declared outcomes should a prediction or forecast use when `targets` is omitted? `Twin._infer_targets` reads the selected version's roles through `Twin.roles`, takes the contract's `targets` list (`VariableRoles`: `{sources, targets}`) in its stored order, and refuses an empty or unusable list before submitting a simulation. Both verbs keep that one owner. This SDK repair adds no Rust.

## Spec 016 recipe parity design

Question: how can a script inspect, change and build the same recipe a person
edits, through the existing public operations?

Extend `Dataset` for recipe operations and `Workspace` for creation and table
queries. Keep computation in the existing recipe service. Commands carry an
idempotency key; version reads retain pagination and the frozen fingerprint.
Generate the SDK's wire types rather than copying backend model definitions.
The generated access classification says which recipe routes write; a write
enters the sandbox only when `KEPT_MUTATIONS` names it, and the host owns
confirmation.

Rust cap for this lane: **0 added product lines; 3 type-reference substitutions**
in the existing SQL adapter, from the internal request to the generated public
request. The contracts generator may update declarations. No Rust execution
path, worker or algorithm is added.

## Spec 016 readings and document extraction

`workspace.py` owns workspace and source methods. Readings and document extraction call published public operations;
`_reading_types.py` contains the reachable TypeSpec request and response models as generated TypedDict values.
Regenerate it with `python scripts/generate_reading_types.py PLATFORM/contracts/dist/openapi.json`, then run
`scripts/generate_sandbox_surface.py` to update the sandbox manifest and stub. No package version or CI change is
part of this addition.

Extraction methods take the generated public request body. The workspace supplies its id in the URL;
the request holds only extraction settings. Request bodies and responses are generated separately when
path fields must be removed, so publishing a body never changes a result's shape.

## Spec 016 background work and discovery

Public docstrings generate the API reference. Authored workflows live in `docs-src/`. `_public_types.py` is
generated from the platform TypeSpec OpenAPI artifact by `scripts/generate_public_types.py`; do not edit it.

## Spec 016 connectors and source commands

`workspace.py` owns connector handles and workspace source commands. Wire types in
`connector_contracts.py` come from platform TypeSpec; regenerate them before the
sandbox surface and public reference pages. No connector secret enters these methods:
`add_connector` sends only a name and type and stays out of the sandbox, and credentials
are entered in the connector's secure form.

## Spec 016 ontology

`ontology.py` owns ontology reads, command previews and writes, the Foundational Ontologies Library, column facts,
place lookup and location enrichment. Each method calls a published TypeSpec operation and returns a generated wire
type from `_ontology_contracts.py`; do not edit it. Library search sends `query` to the server and returns its order
unchanged; the client ranks nothing.

## Decisions

| # | Decision | Why | Decided |
|---|---|---|---|
| 1 | Recipe methods use the public operation and generated wire types. | A second recipe implementation or hand-copied response model would drift from the service. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 2 | A recipe route's read or write classification comes from its generated public access metadata, retaining `mutates: true` for writes; a classified write enters the sandbox only when named in `KEPT_MUTATIONS` (row 6). | Inferring write permission from HTTP method alone cannot distinguish preview from creation. Replaces admitting every classified write, which the twins slice's named admission supersedes (merge of both slices, 27 Nov). | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 3 | `Dataset.update_settings` takes the generated `SettingsPatchBody` for the public operation. | `SettingsChange` is an internal model flattened into that operation's request and is not reachable under its own name in the public SDK generation. Adding a duplicate or an extra generator root would hide the incorrect dependency; the public body already omits the path's recipe id. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 4 | Create and edit datasets through the existing workspace dataset endpoints and return the unwrapped saved document. Link sources unwraps its data envelope. | The recipe create/edit endpoints duplicated the public owner and disagreed on validation and null clearing. Casting a transport envelope to its payload type hid the actual response. Update no longer promises optimistic concurrency or caller-controlled idempotency, which that handler does not offer. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 5 | Spec 016 SDK parity: return typed handles for paginated twin discovery, simulation search and stored score results. | Returning raw response envelopes would expose transport details and duplicate the existing result classes. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 6 | Spec 016 T033: exclude writes by default; admit named twin, recipe, reading, document-extraction, background-job cancellation, endpoint-probe, connector, source-command and ontology methods with published operations and reasons. Credential parameters always exclude a method. | Supersedes blanket admission: it exposed other areas and credential entry. Simulation and scoring submissions remain writes, subject to the host confirmation gate (simulations superseded 29 Nov: an `execute` access, not a write; scripts/README.md row 16). | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 7 | Stored summaries: preserve `SimulationResult.summary`'s existing endpoint call. | Supersedes the stored-field shortcut: changing this property needs Viktor's approval. The missing public summary endpoint remains a parity gap and the sandbox excludes this property. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 8 | Target inference: `Twin._infer_targets` reads the `targets` list of the contract's `VariableRoles` (`{sources, targets}`) through `Twin.roles`, preserving names and order. | Supersedes the 27 Nov mapping predicate (`{variable: role}`): neither platform path returns that shape (the stored `variableRoles` and the data service's suggestion are both `VariableRoles`), so every `forecast()` and `predict()` without `targets=` raised. The eval hit it on 8 of 8 calls. Reading the contract restores the documented behaviour rather than changing it. | 29 Nov 2026, proposed by the spec 016 lane at the coordinator's request; Viktor and Ayman can overrule |
| 9 | Workspace listings: walk cursors once in `Workspace._list`; collections, named lookup and simulation search share it. | Independent loops let `list_twins` find assets that `twin(name)` missed; missing or repeated cursors raise rather than returning a partial list. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 10 | Generate reading and document value types from TypeSpec's OpenAPI graph. | Hand-maintained dict schemas drift and make public docstrings and sandbox signatures disagree. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 11 | Return value objects, not SDK handles, for previews, suggestions and write receipts. | Registering a TypedDict as an opaque sandbox handle would prevent scripts inspecting its rows and revision. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 12 | Mark apply, redetect, table creation, extraction and append as writes in the generated surface, each named in `KEPT_MUTATIONS` (row 6). | Treating all POST requests as reads or excluding these methods would bypass confirmation or leave tool-only capabilities. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 13 | Annotate extraction methods with the generated public body, excluding URL parameters. | The old internal model is not emitted by the public operation graph; a compatibility alias would hide that mismatch and requiring a second workspace id would contradict the public API. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 14 | Send reading and document bodies through `Transport.request(json_body=...)` and return its result under the generated annotation. | The transport already owns serialization and API errors. An HTTP-client `json` keyword is unsupported; adding an alias or casting the response would obscure that boundary. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 15 | Preserve each document suggestion failure's registry code and status; unclassified jobs are `internal_error` (500) and timeouts are `query_timeout` (422). | Mapping every job failure to retryable `upstream_failed` (503) restarted permanent failures. This supersedes the blanket 503 rule; genuine classified transient failures retain transport policy. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 16 | Read workbook formula findings from detection's generated `formulaFindings` field. | A client-side collector included stacked and non-workbook proposals and drifted from the Extract dialog; the Rust detector now owns the answer for every caller. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 17 | Job waits use the existing poller and return terminal failures as values. | Repeating submissions duplicates work; a second poller would drift. Existing simulation waits retain their raise-on-failure default. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 18 | Wire result shapes are generated TypedDicts, not sandbox handles. | Handwritten response models drift from TypeSpec and a remote handle is wrong for a completed JSON result. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 19 | Cancellation and endpoint probes appear as writes in the surface, each named in `KEPT_MUTATIONS` (row 6) with its published operation. | Calling a probe a read would bypass confirmation before an external request. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 20 | Both endpoint probes accept only the generated public probe fields and reject unknown keys before transport. | Copying the stored import config admitted headers and sync state; maintaining a handwritten allowlist would drift from TypeSpec. Authentication uses the existing connector credential flow. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 21 | Dataset search returns name/description matches, or newest datasets for an empty query, with columns from completed stored versions. | Padding a failed search with unrelated rows misled callers; untyped recipe output fields were not the version's contract. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 22 | Generate connector request and result dictionaries from TypeSpec. | Hand-maintained mirrors drift on variants, inherited fields and optionality. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 23 | Return existing background run/copy state and require caller command ids. | Hidden polling and new retry identities obscure pending work and can duplicate writes. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 24 | The sandbox classifies writes; ordinary SDK calls execute directly. Connector and source-command writes enter the sandbox only when named in `KEPT_MUTATIONS` (row 6). | An SDK-side confirmation service would duplicate the host's confirmation owner. Replaces the connector slice's unnamed blanket reason for its writes (merge with the facts slice, 27 Nov). | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 25 | Credential setup opens the connector-bound secure form; `add_connector` sends no secret and is excluded from the sandbox. | Raw secret parameters and invented credential references would expose secrets or falsely claim storage. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 26 | Read the complete grants before calling share_source; it replaces the list. | A one-grant example silently removed unrelated grants; source metadata strips grants, so a full-access grants read is explicit. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 27 | Use the registered name returned by the server. | Deriving it from the request or id disagreed with the catalogue title chosen by the server. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 28 | Ontology methods call published TypeSpec operations and return generated wire types. Ontology writes enter the sandbox only when named in `KEPT_MUTATIONS` (row 6) with their operation. | Hand-written result models and tool RPC wrappers would drift from the public API. Replaces the ontology slice's unnamed confirmation reasons (merge with the connectors slice, 27 Nov). | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 29 | Library search sends the query to the catalog owner and returns its order unchanged. | Ranking manifest dictionaries in the public client disagreed with tool search. The server owns relevance and missing-version behaviour. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 30 | Place lookup uses the generated forward/reverse request union and result, through the published read operation. | A raw tool relay or a second geocoder in the SDK would bypass the location owner. The consumer is tested against a fake while the Rust producer is pending. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 31 | `rc.ask(...)` and `rc.fields.*` use the TypeSpec `AppCodeControlField` / `AppCodeAsk` vocabulary generated into `_public_types.py`, resolve resource answers to typed SDK handles, and raise `AskDeclined(RootCauseError, PermissionError)` / `AskTimedOut(RootCauseError, TimeoutError)`. `set_ask_handler` is excluded from the sandbox. | One control schema drives chat, apps, MCP, and standalone Python without handwritten mirrors; subclassing `PermissionError` and `TimeoutError` keeps `except rc.AskDeclined` and `except PermissionError` identical across the public SDK and Monty. | 27 Nov 2026, proposed by the interactive lane; Ayman can overrule |

Generation: `python scripts/generate_connector_contracts.py PLATFORM/contracts/dist/openapi.json` and `python scripts/generate_ontology_contracts.py PLATFORM/contracts/dist/openapi.json`, then `python scripts/generate_sandbox_surface.py`. Do not edit `sandbox/surface.json` or `sandbox/rootcause.pyi` directly. This lane leaves the package version and CI unchanged; the repository has no changelog.
