# Public SDK handles

Workspace, Twin, EnvSubset, Group and result objects wrap the public REST API. Their annotations and docstrings feed the reference docs and sandbox surface. Stored run summaries are read from the run document. The SDK does not reimplement the causal engine.

Target inference answers one question: which declared outcomes should a prediction or forecast use when `targets` is omitted? `Twin._infer_targets` reads the selected version's roles, accepts the public `targets` list and the variable-to-role mapping required by existing SDK consumers, and refuses an unusable result before submitting a simulation. Both verbs keep that one owner. This repair adds no Rust; the lane's Rust-only product cap remains **0 lines**.

## Decisions

| Rule | Decision | Why | Decided |
|---|---|---|---|
| Spec 016 SDK parity | Return typed handles for paginated twin discovery, simulation search and stored score results. | Returning raw response envelopes would expose transport details and duplicate the existing result classes. | 2026-11-27, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Spec 016 FR-033 | Include mutating calls in the generated surface, flagging simulation and scoring submissions as writes. | The prototype's blanket exclusion prevented confirmed writes. A POST that stores a run is not a read-only computation. The host remains responsible for confirmation and publication checks. | 2026-11-27, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Stored summaries | Read `resultsSummary.summary` and return an empty string when absent. | The API has no separate simulation summary route, and generating a narrative would change stored-read behavior. | 2026-11-27, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |
| Target inference | Decode both supported role representations in `Twin._infer_targets`, preserving target names and order. | Accepting only the public list shape broke existing prediction and forecast consumers; per-verb decoders or changing their tests would hide the regression. | 2026-11-27, proposed by the spec 016 lane, approved by the coordinator; Ayman can overrule |

Generation: `python scripts/generate_sandbox_surface.py`. Do not edit `sandbox/surface.json` or `sandbox/rootcause.pyi` directly. This lane leaves the package version and CI unchanged; the repository has no changelog.
