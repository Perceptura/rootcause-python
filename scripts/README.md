# SDK generators

After `npm run contracts` in the platform repository, run:

```sh
python scripts/generate_connector_contracts.py /path/to/platform/contracts/dist/openapi.json
python scripts/generate_sandbox_surface.py
python scripts/generate_mkdocs_pages.py
python scripts/generate_gitbook_reference.py --output-dir build/reference
```

The connector generator follows referenced models, inherited properties, required
fields and typed maps. The surface generator classifies methods for the host and
embeds the generated types into the editor stub. Documentation generators consume
public method docstrings and the authored guides.

## Decisions

| Rule | Why, including rejected alternative | Date | Decider |
|---|---|---|---|
| TypeSpec schemas are the connector wire-type input; generated types are included in the sandbox stub. | Handwriting a second set of editor signatures loses typed results and lets the public and sandbox SDKs drift. | 27 Nov 2026 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
