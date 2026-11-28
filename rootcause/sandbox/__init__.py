"""Scripts in the sandbox: app endpoints, and the SDK surface a sandboxed script may call.

An app is an `app.py` written against this SDK. The platform runs it in Monty, a
sandboxed Python-subset interpreter, while the real SDK runs outside the
sandbox as the person. Functions the app's page calls are marked with
`@rc.endpoint`:

    import rootcause as rc

    ws = rc.workspace("Retail")
    sales = ws.twin("Weekly sales")

    @rc.endpoint
    def forecast(weeks: int = 26):
        return sales.forecast(horizon=weeks).to_frame()   # records, in the sandbox

Two generated files ship beside this module, read with
`importlib.resources.files("rootcause.sandbox")`:

- `surface.json`: every function, method and attribute a script may call,
  with its parameters, the REST routes it reaches, whether it changes data,
  whether it waits on a long-running job, and how its result crosses into the
  sandbox (a handle, records, or a plain value). What cannot work in the
  sandbox is listed under `excluded`, with the reason.
- `rootcause.pyi`: the type stub a script is checked against before it runs.

Both are written by `scripts/generate_sandbox_surface.py` from this package's
own annotations, and never by hand.
"""

from collections.abc import Callable
from typing import Any, TypeVar

from rootcause.errors import InvalidArgumentError

_F = TypeVar("_F", bound=Callable[..., Any])

_endpoints: dict[str, Callable[..., Any]] = {}


def endpoint(fn: _F) -> _F:
    """Mark a top-level function in an app's `app.py` as an endpoint its page can call.

    The function is registered under its own name and returned unchanged, so
    it still runs as a plain call.

    Args:
        fn: A function defined at the top level of the module.

    Returns:
        `fn`, unchanged.

    Raises:
        InvalidArgumentError: `fn` is not a function, or is nested inside
            another function or a class: the page can only reach top-level
            names.
    """
    name = getattr(fn, "__name__", None)
    if not callable(fn) or not name or getattr(fn, "__qualname__", name) != name:
        raise InvalidArgumentError(
            f"@rc.endpoint marks a top-level function, not {getattr(fn, '__qualname__', fn)!r}"
        )
    _endpoints[name] = fn
    return fn


def endpoints() -> dict[str, Callable[..., Any]]:
    """The functions marked with `@rc.endpoint` so far, by name.

    Returns:
        A copy of the registry: name to function.
    """
    return dict(_endpoints)
