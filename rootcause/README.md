# SDK package

Public docstrings generate the API reference. Authored workflows live in `docs-src/`. `_public_types.py` is
generated from the platform TypeSpec OpenAPI artifact by `scripts/generate_public_types.py`; do not edit it.

## Decisions

| Rule | Why, including the rejected alternative | Date | Decider |
|---|---|---|---|
| Job waits use the existing poller and return terminal failures as values. | Repeating submissions duplicates work; a second poller would drift. Existing simulation waits retain their raise-on-failure default. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Wire result shapes are generated TypedDicts, not sandbox handles. | Handwritten response models drift from TypeSpec and a remote handle is wrong for a completed JSON result. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Cancellation and endpoint probes appear as writes in the surface. | Calling a probe a read would bypass confirmation before an external request. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Both endpoint probes accept only the generated public probe fields and reject unknown keys before transport. | Copying the stored import config admitted headers and sync state; maintaining a handwritten allowlist would drift from TypeSpec. Authentication uses the existing connector credential flow. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Dataset search returns name/description matches, or newest datasets for an empty query, with columns from completed stored versions. | Padding a failed search with unrelated rows misled callers; untyped recipe output fields were not the version's contract. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
