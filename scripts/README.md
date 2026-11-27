# SDK generation

`generate_recipe_contracts.py` reads the platform's compiled TypeSpec OpenAPI
and emits recipe/table wire types and published access metadata. It selects the
public body when an operation distinguishes it from the internal request.
`generate_sandbox_surface.py` then reads SDK methods and their routes to emit
the sandbox surface and stub. The MkDocs and GitBook reference generators read
public method docstrings.

Run after `npm run contracts` in the platform checkout:

```sh
python scripts/generate_recipe_contracts.py /path/to/platform/contracts/dist/openapi.json
python scripts/generate_sandbox_surface.py
```

## Decisions

| Rule | Why, including rejected alternative | Date | Decider |
|---|---|---|---|
| Generate wire types and permissions from TypeSpec, then generate the sandbox surface from SDK methods. | Hand-maintained request dictionaries or a list of permitted mutations would drift from the public operations. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
