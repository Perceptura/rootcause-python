# Sandbox surface

`surface.json` and `rootcause.pyi` are generated from SDK methods.
`recipe_operations.json` is generated from published recipe and table TypeSpec
operations. Its access classification permits their SDK mutations to appear in
the surface with `mutates: true`; the host owns confirmation before execution.

## Decisions

| Rule | Why, including rejected alternative | Date | Decider |
|---|---|---|---|
| Expose a recipe/table mutation only when the generated public operation classifies its route. | A handwritten exception list or treating all POSTs as writes would respectively drift or misclassify read-only previews. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
