# Public SDK

`Workspace`, `Source`, `Dataset`, `Twin`, `EnvSubset`, `Group` and the result objects are handles over the public REST API. Recipe requests and results use types generated from the platform's TypeSpec OpenAPI output. Their annotations and docstrings feed the reference docs and the sandbox surface, which is generated from these methods and their routes. Stored runs and outputs keep their existing handles. The SDK does not reimplement the causal engine.

Target inference answers one question: which declared outcomes should a prediction or forecast use when `targets` is omitted? `Twin._infer_targets` reads the selected version's roles, accepts the existing variable-to-role mapping (`target`, `output` or `outcome`, case-insensitively), and refuses an unusable result before submitting a simulation. Both verbs keep that one owner. Public target lists require explicit `targets` arguments until Viktor approves inference from that shape. This SDK repair adds no Rust.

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

## Decisions

| # | Decision | Why | Decided |
|---|---|---|---|
| 1 | Recipe methods use the public operation and generated wire types. | A second recipe implementation or hand-copied response model would drift from the service. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 2 | A recipe route's read or write classification comes from its generated public access metadata, retaining `mutates: true` for writes; a classified write enters the sandbox only when named in `KEPT_MUTATIONS` (row 6). | Inferring write permission from HTTP method alone cannot distinguish preview from creation. Replaces admitting every classified write, which the twins slice's named admission supersedes (merge of both slices, 27 Nov). | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 3 | `Dataset.update_settings` takes the generated `SettingsPatchBody` for the public operation. | `SettingsChange` is an internal model flattened into that operation's request and is not reachable under its own name in the public SDK generation. Adding a duplicate or an extra generator root would hide the incorrect dependency; the public body already omits the path's recipe id. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 4 | Create and edit datasets through the existing workspace dataset endpoints and return the unwrapped saved document. Link sources unwraps its data envelope. | The recipe create/edit endpoints duplicated the public owner and disagreed on validation and null clearing. Casting a transport envelope to its payload type hid the actual response. Update no longer promises optimistic concurrency or caller-controlled idempotency, which that handler does not offer. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 5 | Spec 016 SDK parity: return typed handles for paginated twin discovery, simulation search and stored score results. | Returning raw response envelopes would expose transport details and duplicate the existing result classes. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 6 | Spec 016 T033: exclude writes by default; admit named twin and recipe methods with published operations and reasons. Credential parameters always exclude a method. | Supersedes blanket admission: it exposed other areas and credential entry. Simulation and scoring submissions remain writes, subject to the host confirmation gate. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 7 | Stored summaries: preserve `SimulationResult.summary`'s existing endpoint call. | Supersedes the stored-field shortcut: changing this property needs Viktor's approval. The missing public summary endpoint remains a parity gap and the sandbox excludes this property. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 8 | Target inference: keep the original mapping predicate in `Twin._infer_targets`, preserving names and order. | Supersedes list-shaped inference: accepting it changed twin behaviour without Viktor's approval. Explicit targets work with the public list shape. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 9 | Workspace listings: walk cursors once in `Workspace._list`; collections, named lookup and simulation search share it. | Independent loops let `list_twins` find assets that `twin(name)` missed; missing or repeated cursors raise rather than returning a partial list. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |

Generation: `python scripts/generate_sandbox_surface.py`. Do not edit `sandbox/surface.json` or `sandbox/rootcause.pyi` directly. This lane leaves the package version and CI unchanged; the repository has no changelog.
