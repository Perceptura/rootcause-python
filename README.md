# rootcause-sdk

[RootCause](https://rootcause.ai) is a causal AI platform: bring your data, discover causal structure, train digital twins, and ask what-if questions. This is the official Python SDK. Full docs: [docs.rootcause.ai](https://docs.rootcause.ai).

## Installation

```bash
pip install rootcause-sdk
```

> **Install `rootcause-sdk`, not `rootcause`.** The PyPI distribution is `rootcause-sdk`; only the
> *import* name is `rootcause`. `pip install rootcause` succeeds and installs an unrelated project.

## Quick start

The quickstart lives in the docs, so there is one canonical version of it:
[docs.rootcause.ai](https://docs.rootcause.ai). It covers installation, how
`rc.login()` resolves credentials, and a DataFrame taken all the way to a
discovered causal graph, with real transcripts throughout.

To read it from this repo, `mise run docs` and open <http://localhost:8000>.

Direct mode keeps platform ceremony out of sight and reuses uploads by content hash:
nothing below mentions a workspace until the next section does.

## Platform mode

The SDK covers source linking, dataset recipes, builds, frozen versions,
preparation overrides and table SQL. See the [recipe guide](docs-src/sdk-recipes.md).

The same classes work against everything your team builds in the RootCause UI:

```python
ws = rc.workspace("Calix Forecasting")

ws.sources["shipments"].to_frame()           # tab-completes live names
ws.upload(df, name="shipments-v2")

twin = ws.twin("C8 Temporal")                # trained by a colleague — just there
fc = twin.forecast(horizon=24)
fc.to_frame()                                # tidy long format, straight to pandas

twin.ask("what happens to bookings if we cut trade shows entirely?")
```

Repair CSV parsing, split Excel workbooks into tables, inspect formula findings, and extract or append document data with the [readings and documents guide](docs-src/sdk-readings-and-documents.md).

## Background work and discovery

Wait for or cancel background jobs, inspect organisation usage, find prepared datasets and application dependencies,
search conversation history and product documentation, and probe HTTP endpoints through saved connectors.
See [Background work and workspace discovery](docs-src/sdk-background-and-discovery.md).

## Connected data

Discover sources and connectors, mount a scope, resync stored tables, materialise a
selection and copy mounted files. Register REST APIs and open their secure credential
form; move, share and unlink workspace sources or choose ordering columns. See the
[connector guide](docs-src/sdk-sources-from-connectors.md) for examples and write-confirmation behaviour.

## The power-user primitive

Every simulation family is a wrapper over conditional sampling. The SDK exposes it raw:

```python
draws = twin.sample(n=10_000, do={"price": rc.pct(+10)}, where={"region": "FL"}, seed=42)
draws.to_frame()                             # one row per joint posterior draw
```

Interventions: `rc.set(value)`, `rc.pct(+15)`, `rc.add(-5)`, `rc.prob("yes", 0.8)`, `rc.adjust_prob("yes", +10)`, `rc.members(include=[...], size=4)`. Bare values mean `rc.set`. Conditions: `{"region": "EMEA"}` or `{"re75": ("<", 5000)}`.

## Ontology queries

Inspect concepts and their graph, preview and apply ontology commands, search and attach foundational
ontologies, read version facts, override column meaning, resolve places, and start location enrichment.
Place lookup requires a deployment serving the geocoding operation. See the
[ontology guide](docs-src/sdk-ontology-queries.md) for examples and access requirements.

Anchor SQL: SQL over concepts, not tables. Concepts go by quoted name and the
ontology plans the joins — no FROM tables, no JOINs:

```python
onto = ws.ontology
onto.concepts

onto.sql('SELECT "customer", sum("revenue") WHERE "region" = \'US\' GROUP BY "customer"').to_frame()
onto.sql('SELECT time(month), avg("revenue") GROUP BY time(month)').to_frame()
onto.sql("SHOW CONCEPTS").to_frame()
```

## Workspace twins and saved runs

Discover and train workspace twins, save environment groups, search earlier simulations and score prediction rows through the public API. `ws.list_twins()`, `ws.list_simulations()`, `ws.simulation(run_id)` and `ws.scored_rows(run_id)` return typed handles. See [Working with Digital Twins](docs-src/sdk-working-with-twins.md) and [Temporal and Panel Twins](docs-src/sdk-temporal-and-panel-twins.md).

## Portable twins

```python
twin.save("c8.rctwin")                       # export zip with trained model params
twin2 = rc.load_twin("c8.rctwin")            # later, anywhere, same auth
```

## Authentication

`rc.login()` resolves credentials in order: explicit `api_key="pk_…"` → `ROOTCAUSE_API_KEY` / `ROOTCAUSE_BASE_URL` env vars → cached OAuth token in `~/.rootcause/` → interactive browser login (PKCE; remote kernels get a paste-the-code fallback). Create API keys under **Organisation → API** on your platform.

## Scripts in the sandbox

An app is an `app.py` written against this SDK, run by the platform in Monty, a
sandboxed Python subset, while the real SDK runs outside the sandbox as the
person. `@rc.endpoint` marks the top-level functions the app's page can call.

What a sandboxed script may call is generated from this package's annotations
and ships in the wheel under `rootcause/sandbox/` (read it with
`importlib.resources.files("rootcause.sandbox")`):

- `surface.json`: each function, method and attribute with its parameters, the
  REST routes it reaches, whether it changes data or waits on a job, and how its
  result crosses (`handle`, `records` for a DataFrame, or `value`). What cannot
  run in the sandbox is under `excluded`, with the reason.
- `rootcause.pyi`: the stub a script is type-checked against.

Both are generated, never edited: after changing the package, run
`mise run sandbox:surface`. A test fails when the committed files drift.

## Releasing

Publishing to PyPI is driven entirely by git tags. The tag is the version — `pyproject.toml`
is patched in CI at build time, so don't bother bumping it by hand.

1. Push a tag matching `MAJOR.MINOR.PATCH` (pre-releases like `1.2.0rc1` also work):

   ```bash
   git tag 0.2.0 && git push origin 0.2.0
   ```

2. `build` builds the sdist + wheel and runs `twine check --strict`.
3. `publish` uploads to PyPI automatically — no manual gate. Pushing the tag is the release.

Branch pipelines on the default branch still build (as a sanity check) but never publish.

### Required CI variable

Set as a **masked** and **protected** project-level variable in GitLab
(Settings → CI/CD → Variables):

| Variable         | Purpose                                             |
| ---------------- | --------------------------------------------------- |
| `PYPI_API_TOKEN` | PyPI API token (`pypi-...`), scoped to this project |

It is passed to twine as the password with username `__token__`; nothing is
hardcoded in the pipeline.

## License

MIT
