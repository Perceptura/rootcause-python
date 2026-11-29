# Sandbox surface

`surface.json` and `rootcause.pyi` are generated from SDK methods.
`recipe_operations.json` is generated from published recipe and table TypeSpec
operations. Its access classification permits their SDK mutations to appear in
the surface with `mutates: true`; the host owns confirmation before execution.
Each write also carries its `permission` class (`normal`, `heavy` or
`destructive`), which the host reads to decide what to ask; reads and
simulations carry none (`scripts/README.md`, row 16).

## Decisions

| Rule | Why, including rejected alternative | Date | Decider |
|---|---|---|---|
| Expose a recipe/table mutation only when the generated public operation classifies its route. | A handwritten exception list or treating all POSTs as writes would respectively drift or misclassify read-only previews. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Every write in the surface carries a `permission` class; a simulation is an `execute` access and carries none. | The host reads one class per member from the surface it ships with; a host-side member list would drift. Calling a simulation a heavy write would ask before every forecast. | 2026-11-29 | the arch lead's ruling on simulations, relayed by the coordinator; classes per the code-mode spec CM-FR17 |
