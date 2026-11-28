"""The rootcause package as the generators read it: statically, with griffe.

griffe is the analyser mkdocstrings uses, so nothing is imported and no import
side effect runs at build time. Every script that reads the package's
signatures loads it through here, so they all see the same thing.
"""

from pathlib import Path

import griffe

REPO_ROOT = Path(__file__).resolve().parent.parent


def load_package() -> griffe.Module:
    """The `rootcause` package, aliases resolved, docstrings parsed as google style."""
    return griffe.load(
        "rootcause",
        docstring_parser=griffe.Parser.google,
        resolve_aliases=True,
        search_paths=[str(REPO_ROOT)],
    )


def package_functions(package: griffe.Module) -> dict[str, griffe.Function]:
    """The functions `rootcause/__init__.py` defines, by name.

    griffe files a package member under its submodule when the two share a
    name, so the function `rc.workspace` hides behind the module
    `rootcause.workspace` in `package.members`. Visiting the package's own
    source by itself sees the function.
    """
    path = Path(package.filepath)
    alone = griffe.visit("rootcause", path, path.read_text(), docstring_parser=griffe.Parser.google)
    return {name: member for name, member in alone.members.items() if isinstance(member, griffe.Function)}
