# SDK generators

These scripts read the public package's annotations and docstrings through `sdk_source.py`.
`generate_recipe_contracts.py` reads the platform's compiled TypeSpec OpenAPI and emits
recipe/table wire types and published access metadata. It selects the public body when an
operation distinguishes it from the internal request. `generate_sandbox_surface.py` then reads
SDK methods and their routes to emit the callable sandbox surface and stub; it does not import
or execute SDK methods. The MkDocs and GitBook reference generators read public method docstrings.
Run them after changing public signatures, contracts or admission rules.

Which SDK calls may a script reach? The generator excludes writes by default, admits named twin
and recipe methods with published operations, and records their mutation flags for the host.
This adds no Rust product code.

Run after `npm run contracts` in the platform checkout:

```sh
python scripts/generate_recipe_contracts.py /path/to/platform/contracts/dist/openapi.json
python scripts/generate_sandbox_surface.py
```

## Decisions

| # | Decision | Why | Decided |
|---|---|---|---|
| 1 | Generate wire types and access classifications from TypeSpec, then generate the sandbox surface from SDK methods. | Hand-maintained request dictionaries would drift from the public operations. Rewritten 27 Nov: the classification says whether a recipe route writes; admission is by name (row 3), which replaces admitting every classified write. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 2 | Credential parameters exclude a method even when its name is admitted. | A script must never hold credentials; admitting every write exposed connector credential entry. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 3 | `KEPT_MUTATIONS` names each admitted twin and recipe write and its published operation. Other writes remain excluded. | A blanket write admission claims operations and permissions that other lanes have not published. Mutation flags remain required for host confirmation. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| 4 | Result summary properties remain excluded until their endpoint is published. | Substituting stored fields changes Viktor-owned SDK behaviour; keeping the unsupported property in the stub would promise a call the permission map cannot serve. | 27 Nov 2026, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
