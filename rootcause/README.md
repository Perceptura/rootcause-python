# Public SDK

`Workspace`, `Source` and `Dataset` are handles over the public API. Recipe
requests and results use types generated from the platform's TypeSpec OpenAPI
output. The sandbox surface is generated from these methods and their routes.

## Spec 016 recipe parity design

Question: how can a script inspect, change and build the same recipe a person
edits, through the existing public operations?

Extend `Dataset` for recipe operations and `Workspace` for creation and table
queries. Keep computation in the existing recipe service. Commands carry an
idempotency key; version reads retain pagination and the frozen fingerprint.
Generate the SDK's wire types rather than copying backend model definitions.
Only contract-classified writes enter the sandbox; the host owns confirmation.

Rust cap for this lane: **0 added product lines; 3 type-reference substitutions**
in the existing SQL adapter, from the internal request to the generated public
request. The contracts generator may update declarations. No Rust execution
path, worker or algorithm is added.

## Decisions

| # | Decision | Why | Decided |
|---|---|---|---|
| 4 | Create and edit datasets through the existing workspace dataset endpoints and return the unwrapped saved document. Link sources unwraps its data envelope. | The recipe create/edit endpoints duplicated the public owner and disagreed on validation and null clearing. Casting a transport envelope to its payload type hid the actual response. Update no longer promises optimistic concurrency or caller-controlled idempotency, which that handler does not offer. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 1 | Recipe methods use the public operation and generated wire types. | A second recipe implementation or hand-copied response model would drift from the service. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 2 | A mutation is exposed to scripts only when its route has a generated public access classification, retaining `mutates: true`. | Inferring write permission from HTTP method alone cannot distinguish preview from creation; an unclassified mutation remains refused. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 3 | `Dataset.update_settings` takes the generated `SettingsPatchBody` for the public operation. | `SettingsChange` is an internal model flattened into that operation's request and is not reachable under its own name in the public SDK generation. Adding a duplicate or an extra generator root would hide the incorrect dependency; the public body already omits the path's recipe id. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
