# Public SDK handles

Workspace, Twin, EnvSubset, Group and result objects wrap the public REST API. Their annotations and docstrings feed the reference docs and sandbox surface. Stored runs and outputs keep their existing handles. The SDK does not reimplement the causal engine.

Target inference answers one question: which declared outcomes should a prediction or forecast use when `targets` is omitted? `Twin._infer_targets` reads the selected version's roles, accepts the existing variable-to-role mapping (`target`, `output` or `outcome`, case-insensitively), and refuses an unusable result before submitting a simulation. Both verbs keep that one owner. Public target lists require explicit `targets` arguments until Viktor approves inference from that shape. This SDK repair adds no Rust.

## Decisions

| Rule | Decision | Why | Decided |
|---|---|---|---|
| Spec 016 SDK parity | Return typed handles for paginated twin discovery, simulation search and stored score results. | Returning raw response envelopes would expose transport details and duplicate the existing result classes. | 2026-11-27, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Spec 016 T033 | Exclude writes by default; admit named twin methods with published operations and reasons. Credential parameters always exclude a method. | Supersedes blanket admission: it exposed other areas and credential entry. Simulation and scoring submissions remain writes, subject to the host confirmation gate. | 2026-11-27, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Stored summaries | Preserve `SimulationResult.summary`'s existing endpoint call. | Supersedes the stored-field shortcut: changing this property needs Viktor's approval. The missing public summary endpoint remains a parity gap and the sandbox excludes this property. | 2026-11-27, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Target inference | Keep the original mapping predicate in `Twin._infer_targets`, preserving names and order. | Supersedes list-shaped inference: accepting it changed twin behaviour without Viktor's approval. Explicit targets work with the public list shape. | 2026-11-27, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Workspace listings | Walk cursors once in `Workspace._list`; collections, named lookup and simulation search share it. | Independent loops let `list_twins` find assets that `twin(name)` missed; missing or repeated cursors raise rather than returning a partial list. | 2026-11-27, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |

Generation: `python scripts/generate_sandbox_surface.py`. Do not edit `sandbox/surface.json` or `sandbox/rootcause.pyi` directly. This lane leaves the package version and CI unchanged; the repository has no changelog.
