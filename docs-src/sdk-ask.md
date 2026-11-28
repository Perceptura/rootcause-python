# Asking the user with `rc.ask`

Interactive scripts can pause and collect typed input from the person running them with `rc.ask(...)` and the field builders on `rc.fields`. Every field kind comes from the platform's control vocabulary (`AppCodeControlField`), so the same script renders native controls in chat, apps, and MCP clients and validates answers in standalone Python.

## Asking for one value or a form

Pass a title and one or more `rc.fields.*` definitions. When a single field is given, `rc.ask(...)` returns its value directly; when multiple fields are given, it returns a dictionary keyed by each field's `name`.

```python
import rootcause as rc

horizon = rc.ask(
    "How many weeks ahead should I forecast?",
    rc.fields.number(
        "horizon",
        "Forecast horizon",
        min=1,
        max=52,
        step=1,
        integer=True,
        unit="weeks",
        default=12,
    ),
    why="Sets the forecast length before running the twin.",
)
```

## Choosing workspace resources and dependent columns

Use `rc.fields.resource(...)` to let the person pick from live workspace assets (`"source"`, `"dataset"`, `"digitalTwin"`, `"connector"`, `"ontologyConcept"`, or `"environmentGroup"`). The host populates options under the caller's own access and returns the typed SDK object (`Source`, `Dataset`, `Twin`, `Connector`, `Concept`, or `Group`) — or a list of them when `multiple=True`.

Pair a table picker with `rc.fields.column(..., of="<resource_field>")` to choose one or more columns from the table the person picks:

```python
picked = rc.ask(
    "Choose the table and columns to model",
    rc.fields.resource("table", "Source table", "source"),
    rc.fields.column("target", "Outcome column", "table"),
    rc.fields.column("features", "Predictor columns", "table", multiple=True),
    why="Needed to configure discovery.",
)

source = picked["table"]          # rootcause.Source
target = picked["target"]         # str (verified column on `source`)
features = picked["features"]     # list[str]
```

Outside RootCause code mode, pass `workspace=ws` so `rc.ask(...)` knows which workspace to list resources from.

## Field kinds and constraints

Every builder accepts `help` (a one-line hint), `required` (defaults to `True`), and `default`.

| Builder | Control | Constraints and options |
| --- | --- | --- |
| `rc.fields.resource(name, label, resource)` | Workspace asset picker | `resource` (`source`, `dataset`, `digitalTwin`, `connector`, `ontologyConcept`, `environmentGroup`), `multiple` |
| `rc.fields.column(name, label, of)` | Dependent column picker | `of` (name of an earlier `resource` field in the same ask), `multiple` |
| `rc.fields.choice(name, label, options)` | Select or segmented choice | `options`, `multiple`, `display="select"` or `"segmented"` |
| `rc.fields.range(name, label, min, max)` | Slider or range slider | `min`, `max`, `step`, `pair=True` (returns `[low, high]`) |
| `rc.fields.number(name, label)` | Numeric input | `min`, `max`, `step`, `integer`, `unit` |
| `rc.fields.toggle(name, label)` | Boolean switch | `default` |
| `rc.fields.date(name, label)` | Date or date-time picker | `precision="day"` or `"minute"`, `min`, `max` (ISO 8601) |
| `rc.fields.time_range(name, label)` | Date-range picker | `precision="day"` or `"minute"`, `min`, `max` (ISO 8601); returns `{"from": ms, "to": ms}` |
| `rc.fields.text(name, label)` | Single-line or multiline text | `multiline`, `max_length` (1 to 8000) |

## Handling decline and timeout

Both decline and timeout raise typed SDK exceptions that inherit from `RootCauseError` (and from Python's built-in `PermissionError` and `TimeoutError`, so catching either works in scripts and in the sandbox):

```python
try:
    mode = rc.ask(
        "Choose analysis depth",
        rc.fields.choice("mode", "Depth", ["quick", "full"], display="segmented"),
        timeout=300,
    )
except rc.AskDeclined:
    mode = "quick"
except rc.AskTimedOut:
    raise
```

In code mode, waiting for an answer does not count against the run's execution wall clock, and the wait is capped by the deployment's `APP_CODE_ASK_TIMEOUT` (default 30 minutes). Outside code mode, register a custom prompt handler with `rc.set_ask_handler(fn)` for tests, notebooks, or custom UIs.
