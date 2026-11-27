# SDK ontology tests

## Decisions

| Rule | Why, including rejected alternative | Date | Decider |
|---|---|---|---|
| Transport tests exercise ontology jobs and sandbox write classification without live services. | A live-only test would not isolate identity-free request bodies or distinguish previews from confirmed writes. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
