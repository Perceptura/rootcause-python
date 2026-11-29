"""Typed prompts for interactive scripts (`rc.ask` and `rc.fields`).

A script declares the inputs it needs with `rc.fields.*` — the same control
vocabulary (`AppCodeControlField`) the platform renders in chat and apps — and
calls `rc.ask(title, *fields, why=..., timeout=...)`. Resource fields resolve
to typed SDK handles (`Source`, `Dataset`, `Twin`, `Connector`, `Concept`,
`Group`); a decline raises `AskDeclined`, and an unanswered prompt raises
`AskTimedOut`.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable
from datetime import datetime
from typing import TYPE_CHECKING, Any, Literal
from uuid import uuid4

from rootcause.errors import (
    AskDeclined,
    AskTimedOut,
    InvalidArgumentError,
    RootCauseError,
)
from rootcause.ontology import Concept

if TYPE_CHECKING:
    from rootcause._public_types import (
        AppCodeAsk,
        AppCodeAskAnswer,
        AppCodeAskOption,
        AppCodeChoiceControl,
        AppCodeColumnControl,
        AppCodeControlField,
        AppCodeDateControl,
        AppCodeNumberControl,
        AppCodeRangeControl,
        AppCodeResourceControl,
        AppCodeResourceKind,
        AppCodeTextControl,
        AppCodeTimeRangeControl,
        AppCodeToggleControl,
    )
    from rootcause.workspace import Workspace

AskHandler = Callable[["AppCodeAsk"], "AppCodeAskAnswer | None"]

_MAX_FIELDS = 20
_MAX_TEXT = 8000
_MAX_CHOICES = 500
_DEFAULT_TIMEOUT_SECONDS = 1800
_RESOURCE_KINDS = frozenset({
    "connector",
    "dataset",
    "source",
    "digitalTwin",
    "environmentGroup",
    "ontologyConcept",
})
_DISPLAY_KINDS = frozenset({"select", "segmented"})
_PRECISION_KINDS = frozenset({"day", "minute"})

_state: dict[str, AskHandler | None] = {"handler": None}


def set_ask_handler(handler: AskHandler | None) -> None:
    """Register the host callback that collects answers for `rc.ask(...)`.

    Pass `None` to restore the default terminal prompt. Code-mode sandboxes
    handle `rc.ask` in the host and exclude this function from the sandbox.

    Args:
        handler: Callable receiving an `AppCodeAsk` dict and returning an
            `AppCodeAskAnswer` dict, or `None` when the wait timed out.
    """
    _state["handler"] = handler


def _require_non_empty(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InvalidArgumentError(f"{label} must be a non-empty string")
    return value


def _finite(value: float, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise InvalidArgumentError(f"{label} must be a finite number")
    return value


def _base_field(
    kind: str,
    name: str,
    label: str | None,
    *,
    help: str | None = None,
    required: bool | None = None,
    default: Any = None,
) -> dict[str, Any]:
    _require_non_empty(name, "name")
    field: dict[str, Any] = {"kind": kind, "name": name}
    if label is not None:
        field["label"] = label
    if help is not None:
        if len(help) > 500:
            raise InvalidArgumentError("help must be at most 500 characters")
        field["help"] = help
    if required is not None:
        field["required"] = required
    if default is not None:
        field["default"] = default
    return field


class _Fields:
    """Typed field builders for `rc.ask(...)`, backed by `AppCodeControlField`."""

    def number(
        self,
        name: str,
        label: str | None = None,
        *,
        help: str | None = None,
        required: bool | None = None,
        default: float | None = None,
        min: float | None = None,
        max: float | None = None,
        step: float | None = None,
        integer: bool | None = None,
        unit: str | None = None,
    ) -> "AppCodeNumberControl":
        """Build a numeric input field, optionally bounded and labelled with a unit.

        Args:
            name: Answer key.
            label: Human-readable label shown above the input.
            help: One-line hint shown beneath the label.
            required: Whether an answer is required (defaults to True).
            default: Initial numeric value.
            min: Minimum allowed value.
            max: Maximum allowed value.
            step: Positive increment between values.
            integer: When True, accept only whole numbers.
            unit: Short unit suffix shown after the input (for example `"weeks"`).

        Returns:
            An `AppCodeNumberControl` field dictionary.
        """
        if min is not None:
            _finite(min, "min")
        if max is not None:
            _finite(max, "max")
        if min is not None and max is not None and min > max:
            raise InvalidArgumentError("min must be less than or equal to max")
        if step is not None and (_finite(step, "step") <= 0):
            raise InvalidArgumentError("step must be greater than 0")
        field = _base_field("number", name, label, help=help, required=required, default=default)
        for key, value in (("min", min), ("max", max), ("step", step), ("integer", integer), ("unit", unit)):
            if value is not None:
                field[key] = value
        return field  # type: ignore[return-value]

    def choice(
        self,
        name: str,
        label: str | None,
        options: list[str | int | float | bool],
        *,
        help: str | None = None,
        required: bool | None = None,
        default: Any = None,
        multiple: bool | None = None,
        display: Literal["select", "segmented"] | None = None,
    ) -> "AppCodeChoiceControl":
        """Build a single- or multi-select field over literal options.

        Args:
            name: Answer key.
            label: Human-readable label shown above the control.
            options: Non-empty list of allowed literal values.
            help: One-line hint shown beneath the label.
            required: Whether an answer is required (defaults to True).
            default: Initial selected value (or list when `multiple=True`).
            multiple: When True, allow choosing several options.
            display: `"select"` (dropdown, default) or `"segmented"` (inline buttons).

        Returns:
            An `AppCodeChoiceControl` field dictionary.
        """
        if not options:
            raise InvalidArgumentError("options must contain at least one choice")
        if display is not None and display not in _DISPLAY_KINDS:
            raise InvalidArgumentError(f"display must be one of {sorted(_DISPLAY_KINDS)}")
        field = _base_field("choice", name, label, help=help, required=required, default=default)
        field["options"] = list(options)
        if multiple is not None:
            field["multiple"] = multiple
        if display is not None:
            field["display"] = display
        return field  # type: ignore[return-value]

    def range(
        self,
        name: str,
        label: str | None,
        min: float,
        max: float,
        *,
        help: str | None = None,
        required: bool | None = None,
        default: Any = None,
        step: float | None = None,
        pair: bool | None = None,
    ) -> "AppCodeRangeControl":
        """Build a slider or two-handle range slider between `min` and `max`.

        Args:
            name: Answer key.
            label: Human-readable label shown above the slider.
            min: Lower bound of the slider.
            max: Upper bound of the slider.
            help: One-line hint shown beneath the label.
            required: Whether an answer is required (defaults to True).
            default: Initial value, or `[low, high]` when `pair=True`.
            step: Positive slider increment.
            pair: When True, render two handles returning `[low, high]`.

        Returns:
            An `AppCodeRangeControl` field dictionary.
        """
        _finite(min, "min")
        _finite(max, "max")
        if min > max:
            raise InvalidArgumentError("min must be less than or equal to max")
        if step is not None and (_finite(step, "step") <= 0):
            raise InvalidArgumentError("step must be greater than 0")
        field = _base_field("range", name, label, help=help, required=required, default=default)
        field["min"] = min
        field["max"] = max
        if step is not None:
            field["step"] = step
        if pair is not None:
            field["pair"] = pair
        return field  # type: ignore[return-value]

    def time_range(
        self,
        name: str,
        label: str | None = None,
        *,
        help: str | None = None,
        required: bool | None = None,
        default: Any = None,
        precision: Literal["day", "minute"] | None = None,
        min: str | None = None,
        max: str | None = None,
    ) -> "AppCodeTimeRangeControl":
        """Build a date-range picker returning `{"from": ms, "to": ms}`.

        Args:
            name: Answer key.
            label: Human-readable label shown above the picker.
            help: One-line hint shown beneath the label.
            required: Whether an answer is required (defaults to True).
            default: Initial `{"from": ..., "to": ...}` range.
            precision: `"day"` or `"minute"`.
            min: Earliest allowed ISO 8601 date or timestamp.
            max: Latest allowed ISO 8601 date or timestamp.

        Returns:
            An `AppCodeTimeRangeControl` field dictionary.
        """
        if precision is not None and precision not in _PRECISION_KINDS:
            raise InvalidArgumentError(f"precision must be one of {sorted(_PRECISION_KINDS)}")
        field = _base_field("time-range", name, label, help=help, required=required, default=default)
        for key, value in (("precision", precision), ("min", min), ("max", max)):
            if value is not None:
                field[key] = value
        return field  # type: ignore[return-value]

    def date(
        self,
        name: str,
        label: str | None = None,
        *,
        help: str | None = None,
        required: bool | None = None,
        default: str | None = None,
        precision: Literal["day", "minute"] | None = None,
        min: str | None = None,
        max: str | None = None,
    ) -> "AppCodeDateControl":
        """Build a single date or date-time picker returning an ISO 8601 string.

        Args:
            name: Answer key.
            label: Human-readable label shown above the picker.
            help: One-line hint shown beneath the label.
            required: Whether an answer is required (defaults to True).
            default: Initial ISO 8601 date or timestamp string.
            precision: `"day"` or `"minute"`.
            min: Earliest allowed ISO 8601 date or timestamp.
            max: Latest allowed ISO 8601 date or timestamp.

        Returns:
            An `AppCodeDateControl` field dictionary.
        """
        if precision is not None and precision not in _PRECISION_KINDS:
            raise InvalidArgumentError(f"precision must be one of {sorted(_PRECISION_KINDS)}")
        field = _base_field("date", name, label, help=help, required=required, default=default)
        for key, value in (("precision", precision), ("min", min), ("max", max)):
            if value is not None:
                field[key] = value
        return field  # type: ignore[return-value]

    def text(
        self,
        name: str,
        label: str | None = None,
        *,
        help: str | None = None,
        required: bool | None = None,
        default: str | None = None,
        multiline: bool | None = None,
        max_length: int | None = None,
    ) -> "AppCodeTextControl":
        """Build a single-line or multiline text input field.

        Args:
            name: Answer key.
            label: Human-readable label shown above the input.
            help: One-line hint shown beneath the label.
            required: Whether an answer is required (defaults to True).
            default: Initial text value.
            multiline: When True, render a multiline text area.
            max_length: Maximum character count, between 1 and 8000.

        Returns:
            An `AppCodeTextControl` field dictionary.
        """
        if max_length is not None and (not isinstance(max_length, int) or isinstance(max_length, bool) or max_length < 1 or max_length > _MAX_TEXT):
            raise InvalidArgumentError(f"max_length must be an integer between 1 and {_MAX_TEXT}")
        field = _base_field("text", name, label, help=help, required=required, default=default)
        if multiline is not None:
            field["multiline"] = multiline
        if max_length is not None:
            field["maxLength"] = max_length
        return field  # type: ignore[return-value]

    def toggle(
        self,
        name: str,
        label: str | None = None,
        *,
        help: str | None = None,
        required: bool | None = None,
        default: bool | None = None,
    ) -> "AppCodeToggleControl":
        """Build a boolean toggle switch field.

        Args:
            name: Answer key.
            label: Human-readable label shown beside the toggle.
            help: One-line hint shown beneath the label.
            required: Whether an answer is required (defaults to True).
            default: Initial boolean state.

        Returns:
            An `AppCodeToggleControl` field dictionary.
        """
        return _base_field("toggle", name, label, help=help, required=required, default=default)  # type: ignore[return-value]

    def resource(
        self,
        name: str,
        label: str | None,
        resource: "AppCodeResourceKind",
        *,
        help: str | None = None,
        required: bool | None = None,
        multiple: bool | None = None,
    ) -> "AppCodeResourceControl":
        """Build a picker over live workspace resources that returns typed SDK objects.

        Args:
            name: Answer key.
            label: Human-readable label shown above the picker.
            resource: One of `"source"`, `"dataset"`, `"digitalTwin"`, `"connector"`,
                `"ontologyConcept"`, or `"environmentGroup"`.
            help: One-line hint shown beneath the label.
            required: Whether an answer is required (defaults to True).
            multiple: When True, allow picking several resources (returns a list).

        Returns:
            An `AppCodeResourceControl` field dictionary.
        """
        if resource not in _RESOURCE_KINDS:
            raise InvalidArgumentError(f"resource must be one of {sorted(_RESOURCE_KINDS)}")
        field = _base_field("resource", name, label, help=help, required=required)
        field["resource"] = resource
        if multiple is not None:
            field["multiple"] = multiple
        return field  # type: ignore[return-value]

    def column(
        self,
        name: str,
        label: str | None,
        of: str,
        *,
        help: str | None = None,
        required: bool | None = None,
        multiple: bool | None = None,
    ) -> "AppCodeColumnControl":
        """Build a column picker dependent on an earlier table `resource` field in the same ask.

        Args:
            name: Answer key.
            label: Human-readable label shown above the picker.
            of: Name of an earlier `rc.fields.resource(...)` field in the same `rc.ask(...)`.
            help: One-line hint shown beneath the label.
            required: Whether an answer is required (defaults to True).
            multiple: When True, allow picking several column names (returns a list).

        Returns:
            An `AppCodeColumnControl` field dictionary.
        """
        _require_non_empty(of, "of")
        field = _base_field("column", name, label, help=help, required=required)
        field["of"] = of
        if multiple is not None:
            field["multiple"] = multiple
        return field  # type: ignore[return-value]


fields = _Fields()


def _parse_iso(value: str) -> datetime:
    text = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as error:
        raise InvalidArgumentError(f"invalid ISO 8601 date: {value!r}") from error
    return parsed.replace(tzinfo=None)


def _column_names(item: Any) -> list[str] | None:
    doc = getattr(item, "doc", None)
    raw = doc.get("schema") if isinstance(doc, dict) else None
    if not raw and hasattr(item, "schema"):
        try:
            raw = item.schema
        except RootCauseError:
            # Columns are a hint on the option; a handle whose schema cannot be read is offered without them.
            raw = None
    if not raw:
        return None
    if hasattr(raw, "to_dict"):
        entries = raw.to_dict(orient="records")
    elif isinstance(raw, list):
        entries = raw
    else:
        return None
    names: list[str] = []
    for entry in entries:
        if isinstance(entry, str):
            names.append(entry)
        elif isinstance(entry, dict):
            col = entry.get("field") or entry.get("name")
            if col:
                names.append(str(col))
    return names


def _list_resources(workspace: Any, kind: str) -> list[Any]:
    if workspace is None:
        return []
    if kind == "source":
        return list(workspace.sources)
    if kind == "dataset":
        return list(workspace.datasets)
    if kind == "digitalTwin":
        return list(workspace.twins)
    if kind == "connector":
        return list(workspace.connectors)
    if kind == "ontologyConcept":
        onto = workspace.ontology
        return [Concept(onto, doc) for doc in onto._concepts_raw()]
    if kind == "environmentGroup":
        groups: list[Any] = []
        for twin in workspace.twins:
            groups.extend(getattr(twin, "groups", []) or [])
        return groups
    return []


def _offer_resources(
    ask_payload: dict[str, Any],
    workspace: Any,
) -> dict[str, dict[str, Any]]:
    offered: dict[str, dict[str, Any]] = {}
    options: dict[str, list["AppCodeAskOption"]] = {}
    for field in ask_payload["fields"]:
        if field.get("kind") != "resource":
            continue
        name = field["name"]
        items = _list_resources(workspace, field["resource"])[:_MAX_CHOICES]
        by_id: dict[str, Any] = {}
        field_options: list["AppCodeAskOption"] = []
        for item in items:
            item_id = str(getattr(item, "id", ""))
            if not item_id:
                continue
            label = str(getattr(item, "name", item_id))
            option: dict[str, Any] = {"value": item_id, "label": label}
            if field["resource"] in {"source", "dataset"}:
                cols = _column_names(item)
                if cols is not None:
                    option["columns"] = cols
            by_id[item_id] = item
            field_options.append(option)  # type: ignore[arg-type]
        if field_options:
            options[name] = field_options
        offered[name] = by_id
    if options:
        ask_payload["options"] = options
    return offered


def _check_each(value: Any, multiple: bool) -> list[Any]:
    if multiple:
        if not isinstance(value, list):
            raise InvalidArgumentError("expected a list of values for multiple=True field")
        return value
    if isinstance(value, list):
        raise InvalidArgumentError("expected a single value for multiple=False field")
    return [value]


def _check_and_hydrate(
    ask_payload: dict[str, Any],
    answer: dict[str, Any],
    offered: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    if answer.get("askId") != ask_payload["id"]:
        raise InvalidArgumentError("answer askId does not match the prompt")
    outcome = answer.get("outcome")
    if outcome == "declined":
        raise AskDeclined("The prompt was declined.")
    if outcome != "answered":
        raise InvalidArgumentError(f"unexpected ask outcome: {outcome!r}")
    raw_values = answer.get("values") or {}
    if not isinstance(raw_values, dict):
        raise InvalidArgumentError("answer values must be a mapping")
    known_names = {f["name"] for f in ask_payload["fields"]}
    unknown = set(raw_values) - known_names
    if unknown:
        raise InvalidArgumentError(f"unknown answer field(s): {', '.join(sorted(unknown))}")

    checked_raw: dict[str, Any] = {}
    hydrated: dict[str, Any] = {}
    options_map: dict[str, list[dict[str, Any]]] = ask_payload.get("options", {})

    for field in ask_payload["fields"]:
        name = field["name"]
        value = raw_values.get(name)
        if value is None:
            value = field.get("default")
        if value is None:
            if field.get("required", True):
                raise InvalidArgumentError(f"field {name!r} is required")
            checked_raw[name] = None
            hydrated[name] = None
            continue

        kind = field["kind"]
        if kind == "number":
            num = _finite(value, name)
            if field.get("min") is not None and num < field["min"]:
                raise InvalidArgumentError(f"field {name!r} must be >= {field['min']}")
            if field.get("max") is not None and num > field["max"]:
                raise InvalidArgumentError(f"field {name!r} must be <= {field['max']}")
            if field.get("integer") and float(num).is_integer() is False:
                raise InvalidArgumentError(f"field {name!r} must be an integer")
            checked_raw[name] = value
            hydrated[name] = value
        elif kind == "range":
            if field.get("pair"):
                if not isinstance(value, (list, tuple)) or len(value) != 2:
                    raise InvalidArgumentError(f"field {name!r} must be a [low, high] pair")
                low, high = _finite(value[0], name), _finite(value[1], name)
                if low < field["min"] or high > field["max"] or low > high:
                    raise InvalidArgumentError(f"field {name!r} out of range [{field['min']}, {field['max']}]")
                checked_raw[name] = [low, high]
                hydrated[name] = [low, high]
            else:
                num = _finite(value, name)
                if num < field["min"] or num > field["max"]:
                    raise InvalidArgumentError(f"field {name!r} out of range [{field['min']}, {field['max']}]")
                checked_raw[name] = num
                hydrated[name] = num
        elif kind == "choice":
            picked = _check_each(value, bool(field.get("multiple")))
            allowed = field["options"]
            for item in picked:
                if not any(type(item) is type(opt) and item == opt for opt in allowed):
                    raise InvalidArgumentError(f"field {name!r} has invalid choice {item!r}")
            checked_raw[name] = value
            hydrated[name] = value
        elif kind == "time-range":
            if not isinstance(value, dict) or set(value) - {"from", "to"}:
                raise InvalidArgumentError(f"field {name!r} must be a {{'from', 'to'}} object")
            start = _finite(value["from"], f"{name}.from") if value.get("from") is not None else None
            end = _finite(value["to"], f"{name}.to") if value.get("to") is not None else None
            if start is not None and end is not None and start > end:
                raise InvalidArgumentError(f"field {name!r} has from > to")
            checked_raw[name] = value
            hydrated[name] = value
        elif kind == "date":
            if not isinstance(value, str):
                raise InvalidArgumentError(f"field {name!r} must be an ISO 8601 date string")
            parsed = _parse_iso(value)
            if field.get("min") is not None and parsed < _parse_iso(field["min"]):
                raise InvalidArgumentError(f"field {name!r} is before min {field['min']}")
            if field.get("max") is not None and parsed > _parse_iso(field["max"]):
                raise InvalidArgumentError(f"field {name!r} is after max {field['max']}")
            checked_raw[name] = value
            hydrated[name] = value
        elif kind == "text":
            if not isinstance(value, str):
                raise InvalidArgumentError(f"field {name!r} must be a string")
            cap = min(int(field.get("maxLength") or _MAX_TEXT), _MAX_TEXT)
            if len(value) > cap:
                raise InvalidArgumentError(f"field {name!r} exceeds maximum length {cap}")
            checked_raw[name] = value
            hydrated[name] = value
        elif kind == "toggle":
            if not isinstance(value, bool):
                raise InvalidArgumentError(f"field {name!r} must be a boolean")
            checked_raw[name] = value
            hydrated[name] = value
        elif kind == "resource":
            picked = _check_each(value, bool(field.get("multiple")))
            by_id = offered.get(name, {})
            resolved = []
            for item_id in picked:
                if not isinstance(item_id, str) or item_id not in by_id:
                    raise InvalidArgumentError(f"field {name!r} choice {item_id!r} was not offered")
                resolved.append(by_id[item_id])
            checked_raw[name] = value
            hydrated[name] = resolved if field.get("multiple") else resolved[0]
        elif kind == "column":
            table_id = checked_raw.get(field["of"])
            if not isinstance(table_id, str):
                raise InvalidArgumentError(f"field {name!r} requires a single chosen resource in {field['of']!r}")
            table_opt = next((opt for opt in options_map.get(field["of"], []) if opt["value"] == table_id), None)
            known_cols = set((table_opt or {}).get("columns") or [])
            picked = _check_each(value, bool(field.get("multiple")))
            for col in picked:
                if not isinstance(col, str) or col not in known_cols:
                    raise InvalidArgumentError(f"column {col!r} is not on the chosen table")
            checked_raw[name] = value
            hydrated[name] = value
        else:
            raise InvalidArgumentError(f"unsupported field kind: {kind!r}")

    return hydrated


def _terminal_prompt(ask_payload: dict[str, Any]) -> dict[str, Any]:
    if not sys.stdin or not sys.stdin.isatty():
        raise AskDeclined(
            "No interactive terminal or ask handler is available; register one with rc.set_ask_handler(...)."
        )
    print(f"\n{ask_payload['title']}")
    if ask_payload.get("why"):
        print(f"  {ask_payload['why']}")
    values: dict[str, Any] = {}
    for field in ask_payload["fields"]:
        name = field["name"]
        label = field.get("label") or name
        prompt = f"  {label}"
        if "default" in field and field["default"] is not None:
            prompt += f" [{field['default']}]"
        prompt += ": "
        try:
            raw = input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            return {"askId": ask_payload["id"], "outcome": "declined", "values": {}}
        if not raw:
            continue
        kind = field["kind"]
        if kind == "toggle":
            values[name] = raw.lower() in {"1", "true", "yes", "y"}
        elif kind == "number":
            values[name] = int(raw) if field.get("integer") else float(raw)
        elif kind == "range":
            values[name] = json.loads(raw) if field.get("pair") else float(raw)
        elif kind == "time-range":
            values[name] = json.loads(raw)
        elif field.get("multiple"):
            values[name] = [part.strip() for part in raw.split(",") if part.strip()]
        else:
            values[name] = raw
    return {"askId": ask_payload["id"], "outcome": "answered", "values": values}


def _dispatch(ask_payload: dict[str, Any], workspace: Any) -> dict[str, Any]:
    offered = _offer_resources(ask_payload, workspace)
    handler = _state["handler"]
    answer = handler(ask_payload) if handler is not None else _terminal_prompt(ask_payload)  # type: ignore[arg-type]
    if answer is None:
        raise AskTimedOut("The prompt timed out before an answer arrived.")
    return _check_and_hydrate(ask_payload, dict(answer), offered)


def ask(
    title: str,
    *fields: "AppCodeControlField",
    why: str | None = None,
    timeout: float | None = None,
    workspace: "Workspace | None" = None,
) -> Any:
    """Pause the script to ask the person for one or more typed inputs.

    In RootCause code mode (chat or MCP), the host presents the form using the
    platform's control vocabulary, fills resource pickers under the run's own
    access, and returns the answered value(s) — typed SDK handles for resource
    fields, validated primitives for everything else. Outside code mode, the
    registered `set_ask_handler` callback or interactive terminal answers.

    When a single field is passed, its value is returned directly. When several
    fields are passed, a dict mapping each field's `name` to its answer is
    returned.

    Args:
        title: Question or form heading shown to the person (1 to 500 characters).
        *fields: One to twenty typed fields built with `rc.fields.*`. A
            `rc.fields.column(...)` field must follow the `rc.fields.resource(...)`
            field it depends on.
        why: Optional short explanation of why the script needs this input.
        timeout: Maximum seconds to wait for an answer. In code mode, capped at
            the deployment's `APP_CODE_ASK_TIMEOUT` (default 30 minutes).
        workspace: Workspace used to populate resource pickers outside code mode.
            Ignored in the code-mode sandbox, where the run is already bound to a
            workspace.

    Returns:
        The single field's typed value when one field is passed, or a
        `dict[str, Any]` keyed by field name when multiple fields are passed.

    Raises:
        InvalidArgumentError: The title, fields, timeout, or answer violates the
            declared constraints.
        AskDeclined: The person declined the prompt.
        AskTimedOut: Nobody answered before `timeout` elapsed.

    Examples:
        >>> picked = rc.ask(
        ...     "Which table and column should I forecast?",
        ...     rc.fields.resource("table", "Table", "source"),
        ...     rc.fields.column("target", "Target column", "table"),
        ...     rc.fields.number("horizon", "Horizon", min=1, max=52, integer=True, unit="weeks", default=12),
        ...     why="The forecast needs a target column and horizon.",
        ... )
    """
    _require_non_empty(title, "title")
    if len(title) > 500:
        raise InvalidArgumentError("title must be at most 500 characters")
    if not fields:
        raise InvalidArgumentError("rc.ask requires at least one field")
    if len(fields) > _MAX_FIELDS:
        raise InvalidArgumentError(f"rc.ask accepts at most {_MAX_FIELDS} fields")
    if timeout is not None and (_finite(timeout, "timeout") <= 0):
        raise InvalidArgumentError("timeout must be a positive number of seconds")

    seen: set[str] = set()
    resources: set[str] = set()
    parsed: list[dict[str, Any]] = []
    for raw in fields:
        if not isinstance(raw, dict) or not raw.get("kind") or not raw.get("name"):
            raise InvalidArgumentError("each field must be built with rc.fields.*")
        if raw["kind"] == "repeatable-group":
            raise InvalidArgumentError("repeatable-group fields are not supported in rc.ask")
        name = str(raw["name"])
        if name in seen:
            raise InvalidArgumentError(f"duplicate field name: {name!r}")
        if raw["kind"] == "column" and raw.get("of") not in resources:
            raise InvalidArgumentError(f"column field {name!r} must reference an earlier resource field")
        seen.add(name)
        if raw["kind"] == "resource":
            resources.add(name)
        parsed.append(dict(raw))

    ask_payload: dict[str, Any] = {
        "id": str(uuid4()),
        "kind": "question",
        "title": title,
        "fields": parsed,
        "timeoutSeconds": max(1, int(timeout)) if timeout is not None else _DEFAULT_TIMEOUT_SECONDS,
    }
    if why is not None and why.strip():
        ask_payload["why"] = why

    answers = _dispatch(ask_payload, workspace)
    if len(parsed) == 1:
        return answers[parsed[0]["name"]]
    return answers
