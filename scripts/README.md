# SDK generators

These scripts read the public package's annotations and docstrings through `sdk_source.py`.
`generate_recipe_contracts.py` reads the platform's compiled TypeSpec OpenAPI and emits
recipe/table wire types and published access metadata. It selects the public body when an
operation distinguishes it from the internal request. `generate_sandbox_surface.py` then reads
SDK methods and their routes to emit the callable sandbox surface and stub; it does not import
or execute SDK methods. The MkDocs and GitBook reference generators read public method docstrings.
Run them after changing public signatures, contracts or admission rules.

`generate_reading_types.py` follows the reading and document extraction operations in the platform's generated
TypeSpec OpenAPI graph and emits `_reading_types.py`. Wire names that are Python keywords use functional
TypedDict declarations. Fields with contract defaults are optional inputs. `generate_sandbox_surface.py` then
carries these value types into `rootcause.pyi` and classifies SDK calls in `surface.json`; generated TypedDicts do
not become opaque SDK handles. Authored SDK guides are listed by `generate_mkdocs_pages.py` and `mkdocs.yml`.
Bodies with URL parameters generate a separate `<ContractName>Body` value with those fields omitted;
response schemas retain every field. SDK annotations use these generated names directly.

Which SDK calls may a script reach? The generator excludes writes by default, admits named twin,
recipe, reading, document-extraction, background-job cancellation, endpoint-probe, connector, source-command
and ontology methods with published operations, and records their mutation flags for the host.
This adds no Rust product code.

`generate_public_types.py --spec <platform>/contracts/dist/openapi.json` writes the selected public wire types
and their transitive dependencies. Then `generate_sandbox_surface.py` regenerates the callable surface and stub.
API reference generators read the resulting public docstrings; authored guides remain in `docs-src/`.
Each generated module carries the TypeSpec models it reaches, so a model such as `StructuredError` can appear in
both `_reading_types.py` and `_public_types.py`; the surface generator treats both copies as one value type.

`generate_connector_contracts.py` follows the connector and source-command models: referenced models, inherited
properties, required fields and typed maps, and emits `connector_contracts.py`. The surface generator embeds these
types into the editor stub as values; the module is not read as package classes. Documentation generators consume
public method docstrings and the authored guides.

`generate_ontology_contracts.py` reads the ontology operations from the same compiled TypeSpec document and emits
`_ontology_contracts.py` as functional TypedDict definitions; the surface generator carries those definitions into
the stub. Do not edit `_ontology_contracts.py`, `surface.json` or `rootcause.pyi`. The authored guide stays in
`docs-src/sdk-ontology-queries.md`.

Run after `npm run contracts` in the platform checkout:

```sh
python scripts/generate_recipe_contracts.py /path/to/platform/contracts/dist/openapi.json
python scripts/generate_reading_types.py /path/to/platform/contracts/dist/openapi.json
python scripts/generate_public_types.py --spec /path/to/platform/contracts/dist/openapi.json
python scripts/generate_connector_contracts.py /path/to/platform/contracts/dist/openapi.json
python scripts/generate_ontology_contracts.py /path/to/platform/contracts/dist/openapi.json
python scripts/generate_sandbox_surface.py
python scripts/generate_mkdocs_pages.py
python scripts/generate_gitbook_reference.py --output-dir build/reference
```

## Decisions

| # | Decision | Why | Decided |
|---|---|---|---|
| 1 | Generate wire types and access classifications from TypeSpec, then generate the sandbox surface from SDK methods. | Hand-maintained request dictionaries would drift from the public operations. Rewritten 27 Nov: the classification says whether a recipe route writes; admission is by name (row 3), which replaces admitting every classified write. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 2 | Credential parameters exclude a method even when its name is admitted. | A script must never hold credentials; admitting every write exposed connector credential entry. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 3 | `KEPT_MUTATIONS` names each admitted twin, recipe, reading, document-extraction, background-job cancellation, endpoint-probe, connector, source-command and ontology write and its published operation. Other writes remain excluded. | A blanket write admission claims operations and permissions that other lanes have not published. Mutation flags remain required for host confirmation. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 4 | Result summary properties remain excluded until their endpoint is published. | Substituting stored fields changes Viktor-owned SDK behaviour; keeping the unsupported property in the stub would promise a call the permission map cannot serve. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 5 | Generate request and result types from reachable TypeSpec schemas and include them in the sandbox stub. | Manual copies diverge from the API, while opaque handles hide fields a script must read. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 6 | Preserve the defaulted-input and reserved-wire-name semantics when generating Python. | Treating every OpenAPI-required field as mandatory input rejects supported defaults; class syntax cannot spell a field named `from`. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 7 | Derive public bodies from operation paths and emit them separately from response models. | Requiring path fields in the body rejects valid public examples; modifying shared response schemas or hand-writing SDK request types would break contract parity. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 8 | Take wire models from compiled TypeSpec, preserving inherited fields and union dependencies. | Copying dictionaries into Python would create a second boundary schema. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 9 | Keep TypedDicts as values in the sandbox stub. | Treating every annotated class as a host handle hides ordinary job and probe results. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 10 | Preserve OpenAPI 3.1 map values from `unevaluatedProperties`, with `additionalProperties` for older schemas. | Reading only the older keyword widened string-valued probe parameters to `Any`, losing contract types. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 11 | A model emitted by both `_reading_types.py` and `_public_types.py` is one value type in the surface; any other repeated class name still stops generation. | Both generators read the same TypeSpec graph. Raising on the shared copies blocked the merge of both slices; merging the generators belongs to a later change, and a silent overwrite of handle classes would hide a real collision. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 12 | TypeSpec schemas are the connector wire-type input; generated types are included in the sandbox stub. | Handwriting a second set of editor signatures loses typed results and lets the public and sandbox SDKs drift. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 13 | Connector writes are admitted one by one in `KEPT_MUTATIONS`, each with its `ConnectorOperations`, `ConnectorSetupOperations` or `SourceCommandOperations` operation; `add_connector` stays excluded. | Replaces the connector slice's shared reason for all its writes, which did not say which operation each reached and bypassed the named-admission rule (row 3). | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 14 | `generate_ontology_contracts.py` reads the platform compiled TypeSpec document; `generate_sandbox_surface.py` carries these same definitions into the sandbox stub. | A second hand-maintained Python type system or erasing results to Any would lose the public contract. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 15 | Ontology writes (`apply`, `attach`, `override_fact`, `enrich_location`) are admitted one by one in `KEPT_MUTATIONS`, each with its `OntologyOperations` or `OntologyPublicOperations` operation. Catalog, graph and place-lookup POSTs are reads. | Replaces the ontology slice's confirmation-only reasons, which did not name the operation each reached (row 3). | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 16 | Every admitted write carries a `permission` class from the platform's `AppCodePermissionClass` (`normal`, `heavy`, `destructive`). `PERMISSION` names the heavy and destructive members, carried from tool mode's `CONFIRMATION_TOOLS` per the code-mode spec's *Permission classes* table (`long_running` to `heavy`, `irreversible` to `destructive`); every other name in `KEPT_MUTATIONS` is `normal`. Generation fails on a write with no class or one outside the vocabulary, a read with a class, or a `PERMISSION` name that is not a written member. A simulation (`POST /workspaces/{id}/simulations`, `EXECUTE_POSTS`) is an `execute` access, not a write, so its members carry no class and leave `KEPT_MUTATIONS`; `Twin.ask` stays excluded by name. | The class lives once, beside the confirmation reason, and the host reads it from the surface it ships with (code-mode CM-FR17, CM-DP17). A host-side list of members by class would be a second owner. Supersedes row 3's "mutation flags" for simulations and `rootcause/README.md` row 6's "Simulation ... submissions remain writes". | 29 Nov 2026, the arch lead's ruling on simulations, relayed by the coordinator; classes per the code-mode spec (CM-FR17), SDK lane A |
