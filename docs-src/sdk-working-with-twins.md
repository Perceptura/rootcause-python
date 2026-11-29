# Python SDK: Working with Digital Twins

This guide covers the full twin lifecycle: inspecting a discovered graph, encoding domain knowledge, training, asking a trained twin every question the platform can answer, sampling raw draws, and moving trained twins between environments. Outputs shown are real transcripts.

## Find, create and train a workspace twin

List the workspace's twins before starting a new model. `list_twins()` follows pagination and returns handles:

```python
import rootcause as rc

ws = rc.workspace("Retail")
for existing in ws.list_twins():
    print(existing.name, existing.kind)

twin = ws.create_twin("Customer model", source_id=ws.source("Customers").id)
twin.discover()
twin.train()
```

Creation does not train automatically. Discovery and training wait for their jobs and return the existing graph and twin handles. Set named outcomes with `twin.set_roles(targets=["Churn"])` before discovery when the question calls for them. The credential needs twin read, write and execute access, plus `jobs:read` for polling. The sandbox marks these calls as `heavy` writes, and `twin.delete()` as `destructive`; running a simulation is not a write. Code-mode execution still refuses writes until the host confirmation gate is connected.

## Find an earlier simulation

```python
runs = ws.list_simulations(twin_id=twin.id, status="completed", scenario_type="prediction")
if runs:
    saved = ws.simulation(runs[0].run_id)
    print(saved.run["status"])
    print(saved.to_frame())
```

The list follows every matching page. Read the stored run through `run` and its outputs through `to_frame()`. The existing `summary` property calls a separate endpoint that the current public API does not serve; this SDK publication does not change that behaviour.

## The causal graph

Discovery returns a `Graph`. Its edges are a DataFrame, and the adjacency matrix comes labelled:

```python
>>> graph = rc.discover(df)
>>> graph.edges
             cause   effect  strength  fixed
0            leads  revenue  0.957978  False
1  marketing_spend    leads  0.864212  False
2      seasonality    leads  0.373061  False

>>> graph.adjacency()
                 marketing_spend  seasonality     leads   revenue
marketing_spend              0.0          0.0  0.864212  0.000000
seasonality                  0.0          0.0  0.373061  0.000000
leads                        0.0          0.0  0.000000  0.957978
revenue                      0.0          0.0  0.000000  0.000000
```

`adjacency` also takes `values="sign"` or `values="bool"`, and `to_numpy()` and `to_networkx()` convert onward (networkx needs `pip install "rootcause-sdk[graph]"`).

> The distribution is `rootcause-sdk`, not `rootcause` — only the *import* name is `rootcause`, and `pip install "rootcause[graph]"` reaches an unrelated PyPI project.

## Domain knowledge

Encode what you know with two verbs. `pin` fixes an edge as present, `forbid` fixes it as absent, and both write into the version's fixed subgraph that discovery and training honour:

```python
>>> graph.pin("marketing_spend", "leads")
>>> graph.edges
             cause   effect  strength  fixed
0            leads  revenue  0.957978  False
1  marketing_spend    leads  0.864212   True
2      seasonality    leads  0.373061  False
```

## Training

```python
>>> twin = graph.train()
>>> twin
Twin('sdk-twin-ab1ea6651290', kind=static, version=jg8U3O9M6ufF1HJW3XSOO, state=trained)
```

`train` blocks until the model is fitted. Calling it on an already trained version returns the twin unchanged with a note: the platform retrains through new versions, not by re-fitting in place.

Retraining is two verbs. `new_version` derives a fresh, untrained version — configuration and causal graph inherited from the base, every training output reset — and `retrain` is `new_version` plus `train` in one call:

```python
>>> fresh = twin.new_version(bump="minor")   # 1.0.0 -> 1.1.0, untrained
>>> trained = twin.retrain()                 # derive + train, blocks until fitted
```

Version numbers never collide: the bumped component skips past any label already taken. To rebuild a *direct-mode* model from scratch (after an engine fix, or a corrupt artifact), `rc.discover(df, force=True)` remains the recovery path.

In platform mode you rarely train at all; a twin someone trained in the UI is ready to query:

```python
>>> twin = ws.twin("C8 Temporal")
```

## Keeping a trained model current

New rows landing in the twin's backing source do not require a retrain. `update()` folds them into the trained model incrementally — seconds, not minutes — and reports what happened rather than failing:

```python
>>> result = twin.update()
>>> result
UpdateResult(status='committed', rows=60)
```

The three statuses are the contract: `committed` (new rows folded in), `up_to_date` (nothing new since the last update), and `retrain_required` (the model can't take these rows incrementally — `result.reasons` says why; call `twin.retrain()`). Static and temporal twins assimilate out of the box. Among panel twins, only multi-environment-temporal ones can assimilate, and only when they opt into the v2 panel engine in the twin builder; a multi-environment-static twin has no v2 option and always needs a retrain. `twin.update_eligibility` answers the same question read-only, so an orchestrator can decide without starting a job. The full monthly-refresh pattern, including the Airflow shape, is in [Temporal and Panel Twins](sdk-temporal-and-panel-twins.md#monthly-refresh-assimilate-instead-of-retrain).

## Asking a trained twin a question

Every simulation family the platform's New Simulation wizard offers has a verb here, and each one blocks until the run completes. Which verb a twin accepts depends on what kind of twin it is, and the SDK refuses the wrong one before submitting anything:

| Question | Verb | Twin kinds |
| --- | --- | --- |
| What will this specific case do? | `predict` | static, multi-environment static |
| What happens over time? | `forecast` | temporal, multi-environment temporal |
| What if we change X? | `intervene` | every kind |
| Why does this happen? | `explain` | every kind |
| What should we change? | `optimise` | every kind |
| How do I reach a goal? | `best_action` | every kind |
| Why is this variable broken? | `root_cause` | every kind |
| Is anything broken at all? | `anomalies` | every kind |
| How is the system trending, and what is brewing? | `monitor` | temporal, multi-environment temporal |

`intervene` and `forecast` have sections of their own further down; the rest are covered here. `score` is a row-wise sibling of `best_action` rather than a family of its own, and has its own section too.

### Prediction

`predict` answers for the rows you hand it: one prediction per input record, with an uncertainty interval around each. Leave the target columns out of the input: those are what the model answers with.

```python
>>> at_risk = pd.DataFrame([
...     {"tenure": 3,  "MonthlyCharges": 85.0, "Contract": "Month-to-month"},
...     {"tenure": 40, "MonthlyCharges": 20.0, "Contract": "Two year"},
... ])
>>> result = twin.predict(at_risk, targets=["Churn"])
>>> result.to_frame()[["row", "prediction", "probabilities"]]
   row prediction                                 probabilities
0    0        Yes  [0.5774936183230309, 0.4225063816769691]
1    1         No  [0.1032418871283461, 0.8967581128716539]
```

The `row` column is the position of the input record each prediction answers for, so the frame joins straight back onto the one you asked about. A second target adds a `variable` column instead of dropping a series, and `confidence=` sets the interval width.

Targets are inferred from the version's variable roles when you leave `targets` off. Prediction reads one row at a time, so it is a static-twin verb: a temporal twin projects forward with `forecast` instead, and says so rather than guessing.

Use the version's declared outcomes without repeating their names:

```python
result = twin.predict(at_risk)
```

Both `predict` and `forecast` use every name in `twin.roles["targets"]`, in its stored order. If the roles do not supply a usable target list, the SDK asks for `targets=[...]` before submitting a simulation.

### Explanation

`explain` asks the model why, and the mode follows from what you name, so you rarely pass `mode` yourself:

```python
>>> twin.explain(effect="Churn")                      # what drives churn
>>> twin.explain(cause="Contract")                    # what contract length goes on to affect
>>> twin.explain(cause="Contract", effect="Churn")    # the paths from one to the other
```

The result carries a ranked driver list with effect sizes, confidence intervals, dose-response curves for numeric causes, and the split between direct and indirect pathways. Panel twins take `environments=` to narrow which environments are explained.

### Optimization

`optimise` searches for the actions that best move your objectives. Objectives are measured by SQL over the sampled frame, which is registered as `df`, `data`, and `dataset`; `decision_vars` is the set of levers the optimizer is allowed to touch:

```python
>>> churn = rc.objective(
...     "Churn share",
...     "SELECT AVG(CASE WHEN Churn = 'Yes' THEN 1.0 ELSE 0.0 END) AS value FROM df",
...     "minimise",
... )
>>> result = twin.optimise([churn], decision_vars=["Contract", "MonthlyCharges"])
```

`rc.objective` takes either spelling of maximise/minimise, plus `unit=` and `weight=` for trading several objectives off against each other. Add `variable_constraints=` to bound how far a lever may move, `metric_constraints=` for guardrails every plan must respect, and `max_changes=` to cap how many variables one plan may touch.

A temporal twin optimizes over a horizon and needs `horizon=`; a static one optimizes a single period and refuses it. Panel twins take `environments=`.

> A categorical outcome has to be counted, not averaged. `SELECT AVG("Churn")` over a text column is not a number, and the run fails inside the engine rather than at submission. Count the category you care about with `CASE WHEN`, as above.

### Best action

`best_action` is the mirror of `optimise`: instead of pushing an objective as far as it will go, it asks for the least you can change and still arrive. Targets are built with `rc.target`:

```python
>>> twin.best_action([rc.target("Churn", "No")], rows=at_risk)
```

Static twins need `rows=`, the baseline states to improve — one row per starting point. A multi-environment static panel takes them too, and solves the same rows in every environment. Temporal twins work from the twin's own trajectory instead and take no rows; there `rc.target(..., at=timestamp)` says when the target has to be met, and `horizon=` bounds how far ahead the solver may act:

```python
>>> twin.best_action([rc.target("revenue", 1.2e6, match="orMore", at=1780272000000)], horizon=12)
```

`match=` decides what counts as arriving — `tolerance` for a band around the value (widened with `tolerance=`), `orMore` for at-least, `orLess` for at-most — and applies on every twin kind. Leave it out and nothing is sent, so each kind keeps its own rule: a tolerance band on a static twin, a 10% band on a temporal `point` or `mean` target, and at-least on a `cumulative` one. `max_changes=` caps how many variables one answer may touch, `constraints=` locks what the business cannot move, and panel twins take `environments=`.

### Diagnosis

Two verbs, and which one you want depends on whether you already know what is wrong. `root_cause` traces one named variable upstream to what actually broke it:

```python
>>> observed = pd.DataFrame([{"tenure": 2, "MonthlyCharges": 105.0, "Churn": "Yes"}])
>>> twin.root_cause("Churn", observed)
```

`anomalies` scans every variable instead, and diagnoses whatever it flags:

```python
>>> twin.anomalies(observed)
```

Both take `target_fpr=` to set detection sensitivity as a false-positive rate (lower flags less), and both need the observations you want diagnosed: there is no scanning the training data by default. On a temporal twin `root_cause` takes a `timestep=` to diagnose and `anomalies` takes a `start_step`/`end_step` window.

Panel twins can either share one set of rows across every environment, by passing a flat list, or give each environment its own by passing a mapping:

```python
>>> twin.anomalies({"uk": uk_rows, "france": fr_rows})
```

### Monitoring

`anomalies` scans a batch of observations once. `monitor` watches a series over time instead: it tracks a system health score across every timestep, separates spikes from trends, and orders the alerts it raises causally so the one that explains the others comes first. Temporal and panel-temporal twins only.

```python
>>> twin.monitor(observed)          # watch rows you already have
>>> twin.monitor(horizon=30)        # watch the twin's own forecast instead
```

It watches one or the other, so passing both is refused rather than silently ignoring one. `parent_tolerance_sigma=` sets how far a variable may sit from what its parents predict before it is called out rather than explained by them, `auto_rca=False` turns off diagnosing each alert as it is raised, and `target_fpr=`, `start_step=` and `end_step=` mean what they do on `anomalies`.

### When there is no verb for it

`ask` runs the platform's own scenario generator over a plain-English question and executes whatever it produces, which reaches the families that have no dedicated verb yet:

```python
>>> result = twin.ask("what happens to bookings if we cut trade shows entirely?")
>>> result.scenario["type"]
'intervention'
```

`result.scenario` is what the translator built, so it doubles as the way to discover a scenario shape you then send yourself.

## Batch scoring

Point the trained model at rows and ask what it would take to change each one's outcome. For every row, the counterfactual engine finds the smallest set of changes that reaches the target — a risk register with an action column:

```python
>>> at_risk = pd.DataFrame([
...     {"customer": "cust-104", "tenure": 3,  "monthly_charge": 92, "support_calls": 5},
...     {"customer": "cust-221", "tenure": 41, "monthly_charge": 45, "support_calls": 0},
... ])
>>> result = twin.score(at_risk, targets=[{"variable": "churn", "value": "no"}])
>>> result.digest["verdictCounts"]
{'flips': 1, 'withinTolerance': 0, 'closestOnly': 0, 'alreadyMet': 1}
>>> result.to_frame()[["label", "flip.variable", "flip.toValue", "changeCount"]]
      label    flip.variable  flip.toValue  changeCount
0  cust-104   monthly_charge          61.0            2
1  cust-221             None           NaN            0
```

This is `best_action` per row rather than per twin: same counterfactual engine, but a dedicated batch endpoint that answers for a register of rows at once and labels each verdict. Static trained twins only; a non-variable column (like `customer` above) becomes the row label. `max_changes=` caps how much each counterfactual may touch, and `constraints=` locks variables the business cannot move.

### Score the rows from an earlier prediction

A prediction's saved rows can be scored directly. `from_rows` selects zero-based row positions and `below` selects rows below the requested confidence threshold; omit them to use the saved run's rows.

```python
prediction = twin.predict([{"tenure": 3, "MonthlyCharges": 92}], targets=["Churn"])
scored = twin.score_prediction(
    prediction.run_id,
    targets=[{"variable": "Churn", "value": "No"}],
    from_rows=[0],
    max_changes=2,
)
print(scored.digest)
print(scored.to_frame())

reopened = ws.scored_rows(scored.run_id)
print(reopened.to_frame())
```

Use the names and categories of your model. A closest-only recommendation did not reach the goal. Read every change and its certainty, preserving the returned row labels; an empty change list can also mean the baseline already meets the target.

## Sweeps

Instead of pinning a variable to one value, sweep it across a grid with `rc.range` and read the full dose-response curve back:

```python
>>> result = twin.intervene({"marketing": rc.range(20, 80, steps=8)}, outcomes=["revenue"])
>>> curve = result.sweep()          # one metric on the run, so no metric= needed
>>> curve.attrs["sweptVariable"]
'marketing'
>>> curve[["causeValue", "effectMean"]].tail(3)
   causeValue  effectMean
5   62.857143   93.858985
6   71.428571  128.703131
7   80.000000  129.031563
```

Each point also carries `effectStd` and a `confidenceInterval`.

One `rc.range` per scenario; every other intervention in it is pinned, so the curve reads as the effect of that one dial in a fixed context.

## Raw sampling

Every simulation the platform offers is built on conditional sampling from the fitted model. The SDK exposes that primitive directly, so you can compute your own estimands instead of waiting for a packaged analysis:

```python
>>> draws = twin.sample(n=2000, seed=42)
>>> draws.to_frame().describe().round(1)
       marketing_spend  seasonality   leads  revenue
count           2000.0       2000.0  2000.0   2000.0
mean              48.2         -0.1   142.8    313.1
std               10.9          1.0    36.9     84.3
min               15.3         -3.6    19.4     60.5
25%               41.2         -0.7   118.2    255.2
50%               48.3         -0.1   141.7    313.0
75%               55.4          0.6   166.8    370.7
max               82.6          2.6   253.0    562.5
```

Apply interventions before sampling with `do=`, and compare against baseline:

```python
>>> boosted = twin.sample(n=2000, do={"marketing_spend": rc.pct(+20)}, seed=42)
>>> pd.DataFrame({
...     "baseline": draws.to_frame().mean(),
...     "do(marketing +20%)": boosted.to_frame().mean(),
... }).round(1)
                 baseline  do(marketing +20%)
marketing_spend      48.2                57.9
seasonality          -0.1                -0.1
leads               142.8               164.9
revenue             313.1               358.0
```

The 20 percent push propagates through the chain the graph discovered: marketing lifts leads, leads lift revenue, and seasonality is untouched because nothing points at it.

**Note:** seeds are reproducible across every twin family. Panel twins sample each environment independently and derive stable per-environment child seeds from your seed, so backtest comparisons are deterministic. Pass `environments=["uk", "france"]` to narrow a panel twin; the returned frame gains an `environment` column.

### Intervention values

A bare value means "set to exactly this". The constructors cover the rest:

| Constructor | Meaning |
| --- | --- |
| `rc.set(120)` | set the variable to 120 |
| `rc.pct(+15)` | relative change of +15 percent |
| `rc.add(-5)` | relative change of -5 units |
| `rc.prob("yes", 0.8)` | set a category's probability to 0.8 |
| `rc.adjust_prob("yes", +10)` | shift a category's probability by 10 percentage points |
| `rc.members(include=["Alice"], size=4)` | set-valued column membership |

Conditions scope any intervention to a subpopulation: `where={"region": "EMEA"}` for equality, or `where={"income": ("<", 5000)}` with any of `== != > < >= <=`.

## Interventions with metrics

`intervene` runs the full simulation machinery server side and blocks for the result. Interventions measure their effect through metrics; the simplest form names outcome columns and gets mean-of-column metrics:

```python
>>> result = twin.intervene({"marketing_spend": rc.pct(+25)}, outcomes=["revenue", "leads"])
>>> result
SimulationResult(intervention, run=VSL59DI43QnsTWDcVszak, status=completed)
>>> result.run           # the stored run metadata
>>> result.to_frame()    # tabular results
```

Full control uses SQL metrics over the sampled frame, which is registered under the table names `df`, `data`, and `dataset`:

```python
>>> result = twin.intervene(
...     {"tech_support": rc.prob("yes", 1.0)},
...     metrics=[rc.metric(
...         "churn_rate",
...         "SELECT AVG(CASE WHEN churn = 'Yes' THEN 1.0 ELSE 0.0 END) AS value FROM df",
...         unit="ratio",
...         higher_is_better=False,
...     )],
... )
```

Calling `intervene` with neither `outcomes` nor `metrics` raises immediately with guidance, before any job is submitted:

```python
>>> twin.intervene({"marketing_spend": rc.pct(+5)})
RootCauseError: Interventions need at least one metric. Pass outcomes=['revenue'] for
mean-of-column metrics, metrics=[rc.metric(...)] for custom SQL, or use
twin.sample(do=...) for raw draws.
```

## Forecasts

Temporal and panel-temporal twins forecast. Target variables are inferred from the version's variable roles when unambiguous, or passed explicitly. [Temporal and Panel Twins](sdk-temporal-and-panel-twins.md) covers forecasting in depth, including attribution and backtest anchoring:

```python
>>> fc = twin.forecast(horizon=24, targets=["revenue"], environments=["uk"])
>>> fc.to_frame()        # environment, series, timestamps, confidence bands
```

## Portable twins

Twin exports carry the trained model parameters, so a `.rctwin` file round-trips to a runnable model:

```python
>>> twin.save("c8.rctwin")
PosixPath('c8.rctwin')
>>> twin2 = rc.load_twin("c8.rctwin")    # later, anywhere, same authentication
```

Compute always stays on the platform; the file makes the model portable between environments, not the algorithms.

## Renaming

`twin.rename()` renames a twin in place and hands the handle back, so it chains:

```python
>>> ws.twin("Digital Twin (3)").rename("Weekly demand")
Twin('Weekly demand', id=dt_8f2c…)
```

Names are unique within a workspace. A name another twin already holds is refused
rather than quietly turned into `Weekly demand (2)`, so what you asked for is what
you get or you hear why not:

```python
>>> ws.twin("experiment-4").rename("Weekly demand")
RootCauseApiError: [409 Conflict] Another digital twin in this workspace is already called 'Weekly demand'.
```

## Cleaning up

`twin.delete()` removes a twin permanently — fitted models, every version, the run history, and the record itself; running workflows are cancelled first. Sources and datasets answer the same verb. There is no undo, which makes the iterate-and-discard loop explicit:

```python
>>> for twin in ws.twins:
...     if twin.name.startswith("experiment-"):
...         twin.delete()
```

`source.delete()` takes the sources derived from it with it. It is refused when a twin was
trained on any of them — the twin would keep its id and lose its history, backtests and any
relink target — and refused when the source is shared into other workspaces, since deleting
it removes it from those too. Both say what blocks them, so the usual move is to deal with
that first — or say so explicitly:

```python
>>> ws.source("orders-2024").delete()
RootCauseApiError: [409 Conflict] This source is the training data of digital twin
'Weekly demand'. Deleting it leaves them without history, backtests or a relink
target — delete those twins first, or repeat this request with force=true.

>>> ws.source("orders-2024").delete(force=True)   # yes, really
```

Deletion needs the matching scope on your key (`digital-twins:delete`, `sources:delete`, `datasets:delete`).

## Next steps

- [Temporal and Panel Twins](sdk-temporal-and-panel-twins.md): time series, environments, scheduled interventions, forecast attribution
- [Ontology Queries](sdk-ontology-queries.md)
- [Interactive Apps in Notebooks](sdk-notebook-apps.md)
- [Python API Reference](sdk-api-reference.md)
