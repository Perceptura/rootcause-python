# SDK ontology

## Decisions

| Rule | Why, including rejected alternative | Date | Decider |
|---|---|---|---|
| Ontology methods call published TypeSpec operations and return generated wire types. The sandbox marks writes for host confirmation. | Hand-written result models and tool RPC wrappers would drift from the public API. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
