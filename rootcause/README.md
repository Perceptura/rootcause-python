# SDK package

`workspace.py` owns connector handles and workspace source commands. Wire types in
`connector_contracts.py` come from platform TypeSpec; regenerate them before the
sandbox surface and public reference pages. No connector secret enters these methods.

## Decisions

| Rule | Why, including rejected alternative | Date | Decider |
|---|---|---|---|
| Generate connector request and result dictionaries from TypeSpec. | Hand-maintained mirrors drift on variants, inherited fields and optionality. | 27 Nov 2026 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Return existing background run/copy state and require caller command ids. | Hidden polling and new retry identities obscure pending work and can duplicate writes. | 27 Nov 2026 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| The sandbox classifies writes; ordinary SDK calls execute directly. | An SDK-side confirmation service would duplicate the host's confirmation owner. | 27 Nov 2026 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Credential setup opens the connector-bound secure form. | Raw secret parameters and invented credential references would expose secrets or falsely claim storage. | 27 Nov 2026 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Read the complete grants before calling share_source; it replaces the list. | A one-grant example silently removed unrelated grants; source metadata strips grants, so a full-access grants read is explicit. | 27 Nov 2026 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Use the registered name returned by the server. | Deriving it from the request or id disagreed with the catalogue title chosen by the server. | 27 Nov 2026 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
