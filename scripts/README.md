# SDK generators

`generate_public_types.py --spec <platform>/contracts/dist/openapi.json` writes the selected public wire types
and their transitive dependencies. Then `generate_sandbox_surface.py` regenerates the callable surface and stub.
API reference generators read the resulting public docstrings; authored guides remain in `docs-src/`.

## Decisions

| Rule | Why, including the rejected alternative | Date | Decider |
|---|---|---|---|
| Take wire models from compiled TypeSpec, preserving inherited fields and union dependencies. | Copying dictionaries into Python would create a second boundary schema. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Keep TypedDicts as values in the sandbox stub. | Treating every annotated class as a host handle hides ordinary job and probe results. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Preserve OpenAPI 3.1 map values from `unevaluatedProperties`, with `additionalProperties` for older schemas. | Reading only the older keyword widened string-valued probe parameters to `Any`, losing contract types. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
