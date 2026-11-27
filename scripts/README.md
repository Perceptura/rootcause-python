# SDK generators

These scripts read the public package's annotations and docstrings through `sdk_source.py`.
`generate_sandbox_surface.py` owns the callable sandbox surface and stub; it does not import
or execute SDK methods. Run it after changing public signatures or admission rules.

The twins correction keeps one question here: which SDK calls may a script reach? The
generator excludes writes by default, admits named twin methods with published operations,
and records their mutation flags for the host. This adds no Rust product code.

## Decisions

| Rule | Why, including the rejected alternative | Date | Decider |
|---|---|---|---|
| Credential parameters exclude a method even when its name is admitted. | A script must never hold credentials; admitting every write exposed connector credential entry. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| `KEPT_MUTATIONS` names each admitted twin write and its published operation. Other writes remain excluded. | A blanket write admission claims operations and permissions that other lanes have not published. Mutation flags remain required for host confirmation. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Result summary properties remain excluded until their endpoint is published. | Substituting stored fields changes Viktor-owned SDK behaviour; keeping the unsupported property in the stub would promise a call the permission map cannot serve. | 2026-11-27 | proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
