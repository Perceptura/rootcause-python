# SDK ontology

## Decisions

| Rule | Why, including rejected alternative | Date | Decider |
|---|---|---|---|
| Ontology methods call published TypeSpec operations and return generated wire types. The sandbox marks writes for host confirmation. | Hand-written result models and tool RPC wrappers would drift from the public API. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Library search sends the query to the catalog owner and returns its order unchanged. | Ranking manifest dictionaries in the public client disagreed with tool search. The server owns relevance and missing-version behavior. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Place lookup uses the generated forward/reverse request union and result, through the published read operation. | A raw tool relay or a second geocoder in the SDK would bypass the location owner. The consumer is tested against a fake while the Rust producer is pending. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
