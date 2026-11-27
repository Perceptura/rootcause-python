# SDK generation

`generate_reading_types.py` follows the reading and document extraction operations in the platform's generated
TypeSpec OpenAPI graph and emits `_reading_types.py`. Wire names that are Python keywords use functional
TypedDict declarations. Fields with contract defaults are optional inputs. `generate_sandbox_surface.py` then
carries these value types into `rootcause.pyi` and classifies SDK calls in `surface.json`; generated TypedDicts do
not become opaque SDK handles. Authored SDK guides are listed by `generate_mkdocs_pages.py` and `mkdocs.yml`.
Bodies with URL parameters generate a separate `<ContractName>Body` value with those fields omitted;
response schemas retain every field. SDK annotations use these generated names directly.

## Decisions

| Rule | Why, including the rejected alternative | Date | Decider |
|---|---|---|---|
| Generate request and result types from reachable TypeSpec schemas and include them in the sandbox stub. | Manual copies diverge from the API, while opaque handles hide fields a script must read. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Preserve the defaulted-input and reserved-wire-name semantics when generating Python. | Treating every OpenAPI-required field as mandatory input rejects supported defaults; class syntax cannot spell a field named `from`. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Derive public bodies from operation paths and emit them separately from response models. | Requiring path fields in the body rejects valid public examples; modifying shared response schemas or hand-writing SDK request types would break contract parity. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
