# SDK generators

## Decisions

| Rule | Why, including rejected alternative | Date | Decider |
|---|---|---|---|
| generate_ontology_contracts.py reads the platform compiled TypeSpec document; generate_sandbox_surface.py carries these same definitions into the sandbox stub. | A second hand-maintained Python type system or erasing results to Any would lose the public contract. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |

Regenerate the ontology types from the platform checkout, then the sandbox artifacts:

```sh
python scripts/generate_ontology_contracts.py /path/to/platform/contracts/dist/openapi.json
python scripts/generate_sandbox_surface.py
```

Run `npm run contracts` in the platform first. The generated SDK dictionary definitions are package
API inputs and outputs; do not edit `_ontology_contracts.py`, `surface.json` or `rootcause.pyi`.
The existing API-reference generators pick up Ontology methods automatically. The authored guide
stays in `docs-src/sdk-ontology-queries.md`, already linked from the guide index and getting-started.
