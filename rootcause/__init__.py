"""RootCause SDK: causal discovery, digital twins, and ontology queries from Python.

Two modes, one object model:

    import rootcause as rc
    rc.login()

    ws = rc.workspace("Calix Forecasting")            # platform mode
    twin = ws.twin("C8 Temporal")
    twin.forecast(horizon=24).to_frame()

    graph = rc.discover(df, target="re78")            # direct mode — no workspace ceremony
    twin = graph.train()
    twin.intervene({"treat": rc.set(1)}, where={"re75": ("<", 5000)})

Conventions throughout: every long-running call blocks with a progress line and
raises `JobFailedError` on failure; everything tabular answers `to_frame()`;
names resolve case-insensitively, with close-match suggestions on a miss.

Every failure is a `RootCauseError` carrying one readable sentence and the thing
to try next — arguments are checked before a request goes out, and no call
raises an httpx, pyarrow or KeyError traceback of its own.
"""

from typing import TYPE_CHECKING, Any, cast

from rootcause import direct as _direct
from rootcause._display import auto_apps
from rootcause._http import Transport, resolve_transport
from rootcause._public_types import (
    ResponseSample,
    RestApiProbeConfig,
    UsageQuery,
    UsageReport,
)
from rootcause.ask import ask, fields, set_ask_handler
from rootcause.errors import (
    AnchorSqlError,
    AskDeclined,
    AskTimedOut,
    AuthenticationError,
    ConnectionFailedError,
    InvalidArgumentError,
    JobFailedError,
    JobTimeoutError,
    KindMismatchError,
    MalformedResponseError,
    MissingDependencyError,
    NotFoundInWorkspaceError,
    RateLimitedError,
    RootCauseApiError,
    RootCauseError,
)
from rootcause.graph import Graph
from rootcause.interventions import (
    add,
    adjust_prob,
    at,
    mean_metrics,
    members,
    metric,
    objective,
    pct,
    prob,
    range,
    set,
    target,
)
from rootcause.ontology import AnchorSqlResult, Ontology
from rootcause.results import (
    ForecastResult,
    PredictionResult,
    SampleDraws,
    ScoreResult,
    SimulationResult,
    UpdateResult,
)
from rootcause.sandbox import endpoint, endpoints
from rootcause.twin import Twin
from rootcause.workspace import Connector, Dataset, Source, Workspace, _validate_probe

if TYPE_CHECKING:
    from pathlib import Path

    import pandas as pd

# The tag is the version: CI patches pyproject at build time, so the installed
# distribution's metadata is the one source of truth. Source checkouts that
# were never built report 0.0.0-dev rather than inventing a number.
try:
    from importlib.metadata import PackageNotFoundError
    from importlib.metadata import version as _dist_version

    __version__ = _dist_version("rootcause-sdk")
except PackageNotFoundError:
    __version__ = "0.0.0-dev"

_session: dict[str, Transport | None] = {"transport": None}


def login(api_key: str | None = None, base_url: str | None = None) -> None:
    """Authenticate the module-level session.

    Credentials resolve in order:

    1. an explicit `api_key` argument,
    2. `ROOTCAUSE_API_KEY`, paired with `ROOTCAUSE_BASE_URL`,
    3. a cached OAuth token in `~/.rootcause`,
    4. an interactive browser login (PKCE; on a remote kernel it prints a URL
       to paste a code back from).

    A session with no terminal and no notebook kernel — a CI job, a scheduled
    script — never opens a browser: with no key and no cached token it raises
    rather than blocking on a login nobody can complete.

    Args:
        api_key: An API key (`pk_...`). When omitted, resolution falls through
            `ROOTCAUSE_API_KEY`, the cached OAuth token in `~/.rootcause/`, then
            an interactive browser login with PKCE.
        base_url: Deployment URL, for example `https://sandbox.rootcause.ai`.
            Falls back to `ROOTCAUSE_BASE_URL`, then the production default.

    Raises:
        AuthenticationError: No credentials, and no way to run a browser login
            here.
        InvalidArgumentError: `base_url` is not an http(s) URL.
    """
    transport = resolve_transport(api_key=api_key, base_url=base_url)
    previous = _session["transport"]
    _session["transport"] = transport
    if previous is not None:
        previous.close()


def _transport() -> Transport:
    if _session["transport"] is None:
        login()
    transport = _session["transport"]
    if transport is None:
        raise AuthenticationError("No authenticated session; call rc.login() first")
    return transport


def whoami() -> dict[str, "Any"]:
    """What the current credential is: ids, scopes, auth type, rate limit.

    Returns:
        `userId`, `organisationId`, `workspaceId` (the pin, or None for
        org-wide), `scopes`, `authType`, and `rateLimit`. Needs no scopes, so it
        is the cheap way to fail fast before starting a workflow.
    """
    envelope = _transport().request("GET", "/api/v1/me")
    return envelope.get("data", envelope)


def test_endpoint(base_url: str, config: RestApiProbeConfig) -> ResponseSample:
    """Sample a keyless API before registering a connector.

    Args:
        base_url: The HTTPS origin of the public API.
        config: REST path, non-secret path/query parameters and response shaping.
            Headers and stored import state are rejected. Use a saved Connector
            and its credential flow for authenticated endpoints.

    Returns:
        A bounded raw sample and candidate paths containing records.

    Raises:
        InvalidArgumentError: Config contains fields outside the public probe
            contract. The request is not sent.
        RootCauseApiError: Access, the origin policy or the upstream API refuses
            the probe. Requires connectors:write and sandbox confirmation.

    Examples:
        >>> rc.test_endpoint("https://api.example.com", {"type": "REST API", "path": "/items"})
    """
    _validate_probe(config)
    result = _transport().request("POST", "/api/v1/connectors/drafts/extensions", json_body={"draft": {"type": "REST API", "settings": {"url": base_url}}, "extension": {"name": "responseSample", "config": {**config, "connectorId": ""}}}, max_attempts=1)
    return cast(ResponseSample, result["sample"])


def usage(query: UsageQuery) -> UsageReport:
    """Read organisation usage, cost, security or reliability.

    Requires organisation settings read access and an organisation credential.

    Args:
        query: Typed report selection and filters. windowDays is 1 to 90.

    Returns:
        The selected report, discriminated by its mode field.

    Raises:
        RootCauseApiError: Access is refused or the service is unavailable.

    Examples:
        >>> rc.usage({"mode": "totals", "windowDays": 7})
    """
    return cast(UsageReport, _transport().request("POST", "/api/v1/usage/query", json_body=query, max_attempts=1))


def workspaces() -> "pd.DataFrame":
    """All workspaces the session can see.

    Returns:
        A DataFrame of `id` and `name`. The SDK's internal scratch workspace is
        excluded.
    """
    import pandas as pd

    envelope = _transport().request("GET", "/api/v1/workspaces")
    rows = [
        {"id": doc.get("id") or doc.get("_id"), "name": doc.get("name")}
        for doc in envelope.get("data", [])
        if doc.get("name") != _direct.SCRATCH_WORKSPACE_NAME
    ]
    return pd.DataFrame(rows, columns=["id", "name"])


def workspace(needle: str, *, create: bool = False) -> Workspace:
    """Resolve a workspace by name or id; create=True creates it when missing.

    Args:
        needle: Workspace name or id. Case-insensitive.
        create: Create the workspace when it does not exist.

    Returns:
        The matching [`Workspace`](#workspace).

    Raises:
        NotFoundInWorkspaceError: The name did not resolve, and `create` is
            False. Carries the closest names as suggestions.
    """
    transport = _transport()
    envelope = transport.request("GET", "/api/v1/workspaces")
    docs = list(envelope.get("data", []))
    for doc in docs:
        if needle in (doc.get("id"), doc.get("_id"), doc.get("name")):
            return Workspace(transport, doc)
    lowered = needle.lower()
    for doc in docs:
        if str(doc.get("name", "")).lower() == lowered:
            return Workspace(transport, doc)
    if create:
        created = transport.request("POST", "/api/v1/workspaces", json_body={"name": needle})
        return Workspace(transport, created.get("data", created))
    import difflib

    names = [str(doc.get("name")) for doc in docs if doc.get("name") and doc.get("name") != _direct.SCRATCH_WORKSPACE_NAME]
    raise NotFoundInWorkspaceError("workspace", needle, difflib.get_close_matches(needle, names, n=5))


def discover(
    frame: "pd.DataFrame",
    target: str | None = None,
    time: str | None = None,
    entity: str | None = None,
    kind: str | None = None,
    name: str | None = None,
    force: bool = False,
    timeout: float = 3600.0,
) -> Graph:
    """Causal discovery on a DataFrame. Compute runs on the platform; nothing user-visible persists.

    Uploads the frame (deduplicated by content hash), creates a twin directly
    over the uploaded source, runs discovery, and returns its graph. Identical
    data reuses the previously discovered twin instantly.

    Args:
        frame: The data to discover over.
        target: Outcome column of interest; recorded for downstream defaults.
        time: Time column. Setting it makes the twin temporal.
        entity: Entity or environment column. Setting it makes the twin
            multi-environment.
        kind: One of `static`, `temporal`, `multi-environment-static`,
            `multi-environment-temporal`. Inferred from `time` and `entity` when
            omitted, and must agree with them when given.
        name: Twin name on the platform. Derived from the data when omitted.
        force: Ignore the reuse cache and re-run discovery from scratch. The
            recovery path when a model is corrupt or predates an engine fix.
        timeout: Seconds to wait for the discovery job.

    Returns:
        The discovered [`Graph`](#graph).

    Raises:
        InvalidArgumentError: `frame` is not a usable, non-empty DataFrame, or
            `target`, `time` or `entity` names a column it does not have.
        KindMismatchError: An explicit `kind` contradicts `time` and `entity`.
        JobFailedError: Discovery ended in a terminal non-success state.
    """
    return _direct.discover(
        frame, target=target, time=time, entity=entity, kind=kind, name=name,
        force=force, transport=_transport(), timeout=timeout,
    )


def load_twin(path: "str | Path", timeout: float = 3600.0) -> Twin:
    """Load a .rctwin export zip back into a runnable twin.

    Args:
        path: Path to a `.rctwin` file written by `Twin.save()`.
        timeout: Seconds to wait for the import job.

    Returns:
        The imported [`Twin`](#twin), trained parameters included.
    """
    return _direct.load_twin(path, transport=_transport(), timeout=timeout)


def render_widget(widget: dict[str, Any], theme: str = "light") -> str:
    """Render a widget payload to a self-contained HTML fragment via the platform renderer.

    Args:
        widget: A widget payload as emitted by the agent and MCP tools.
        theme: `light` or `dark`.

    Returns:
        The HTML string.

    Raises:
        RootCauseApiError: The payload has no session-less rendering. The error
            lists the renderable kinds.
    """
    envelope = _transport().request(
        "POST", "/api/v1/render/widget", json_body={"widget": widget, "theme": theme}
    )
    return str(envelope.get("data", {}).get("html", ""))


__all__ = [
    "AnchorSqlError",
    "AnchorSqlResult",
    "AskDeclined",
    "AskTimedOut",
    "AuthenticationError",
    "ConnectionFailedError",
    "Connector",
    "Dataset",
    "ForecastResult",
    "Graph",
    "InvalidArgumentError",
    "JobFailedError",
    "JobTimeoutError",
    "KindMismatchError",
    "MalformedResponseError",
    "MissingDependencyError",
    "NotFoundInWorkspaceError",
    "Ontology",
    "PredictionResult",
    "RateLimitedError",
    "RootCauseApiError",
    "RootCauseError",
    "SampleDraws",
    "ScoreResult",
    "SimulationResult",
    "Source",
    "Twin",
    "UpdateResult",
    "Workspace",
    "__version__",
    "add",
    "adjust_prob",
    "ask",
    "at",
    "auto_apps",
    "discover",
    "endpoint",
    "endpoints",
    "fields",
    "load_twin",
    "login",
    "mean_metrics",
    "members",
    "metric",
    "objective",
    "pct",
    "prob",
    "range",
    "render_widget",
    "set",
    "set_ask_handler",
    "target",
    "test_endpoint",
    "usage",
    "whoami",
    "workspace",
    "workspaces",
]
