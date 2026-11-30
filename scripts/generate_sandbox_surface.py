"""Write the SDK surface a sandboxed script may call, from the package's own annotations.

Scripts run in Monty, a sandboxed Python subset, and reach the platform only
through the real SDK running outside the sandbox. This script decides what that
door looks like and writes it as package data, so it ships in the wheel:

- `rootcause/sandbox/surface.json`: the callable functions, and per class its
  methods and attributes. Each carries its parameters, its return type, the REST
  routes it can reach (from the `transport.request(...)` and poll call sites it
  leads to), whether it changes data, whether it waits on a job or run, and how
  its result crosses into the sandbox: `handle` (an SDK object the host keeps),
  `records` (a DataFrame, as a list of dicts) or `value`. Each write also carries
  its `permission` class (`normal`, `heavy` or `destructive`); reads and
  simulations, which are not writes, carry none. What cannot work in the sandbox
  is listed under `excluded` with the reason.
- `rootcause/sandbox/rootcause.pyi`: the same surface as a type stub. DataFrames
  are list[dict[str, Any]], and attributes are plain annotations because Monty's
  checker rejects decorators on methods.

    python scripts/generate_sandbox_surface.py           # write both files
    python scripts/generate_sandbox_surface.py --check   # exit 1 when either is stale

Both files are generated, never edited: change the package, then rerun this.
"""

import argparse
import ast
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import griffe
from sdk_source import REPO_ROOT, load_package, package_functions

OUT_DIR = REPO_ROOT / "rootcause" / "sandbox"
SURFACE = OUT_DIR / "surface.json"
STUB = OUT_DIR / "rootcause.pyi"
RECIPE_OPERATIONS = json.loads((OUT_DIR / "recipe_operations.json").read_text())

API_PREFIX = "/api/v1"
HTTP_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}
# Every job and run wait goes through this one poller; reaching it makes a call long-running.
POLLER = "rootcause._http._poll"

# Names whose reason to stay out of the sandbox the signature does not show,
# keyed `Class.method` or by a bare name that holds wherever it appears.
# Everything else is decided by rule in `exclusion()`: DataFrame arguments,
# local paths, raw bytes, credentials, missing return types and unapproved writes.
EXCLUDED = {
    "Workspace.add_connector": "connector credentials belong in the secure credential flow; scripts use register_connector or an existing connector",
    "login": "credentials belong to the host; a script already runs as the person",
    "auto_apps": "a notebook display setting",
    "render_widget": "renders notebook HTML; the page draws results with the platform's own views",
    "console": "a notebook view",
    "sankey": "a notebook view",
    "review": "a notebook view",
    "studio": "a notebook view",
    "endpoints": "the host reads an app's endpoints from app.py; a script has no use for the registry",
    "set_ask_handler": "the host answers rc.ask; a script cannot replace the ask handler",
    "Connector.query": "runs SQL against an external database, outside the platform's own data",
    # Kept out as before simulations became an execute access (CM-FR17), when it was an unnamed write.
    "Twin.ask": "turns plain language into a scenario through the platform's translator; a script states its scenario with the simulation verbs",
    # A script reaches an asset by a literal reference it names (spec 011, R4),
    # so a collection only looks one up: it does not list what the person can see.
    "_Collection.__iter__": "lists every asset of its kind; a script names the assets it uses",
    "_Collection.__len__": "lists every asset of its kind; a script names the assets it uses",
    "_Collection.to_frame": "lists every asset of its kind; a script names the assets it uses",
    **{
        f"{cls}.summary": "the existing summary endpoint has no published operation"
        for cls in ("SimulationResult", "ForecastResult", "PredictionResult")
    },
    # No published operation serves these (30 Nov 2026): the app graph went with the tool agent, and the
    # connector copies' operations were removed until their server half exists.
    "Workspace.describe_system": "no published operation",
    "Connector.copy": "no published operation",
    "Connector.copy_state": "no published operation",
}

# Each admitted write names its published operation; confirmation belongs to the host.
KEPT_MUTATIONS = {
    "Source.apply_reading": "ReadingOperations.apply changes the reading after confirmation",
    "Source.redetect_reading": "ReadingOperations.redetect redetects the reading and replaces rows after confirmation",
    "Source.create_tables": "ReadingOperations.createTables creates tables after confirmation",
    "Workspace.documents_to_dataset": "DocumentExtractionOperations.extract starts extraction after confirmation",
    "Workspace.append_documents_to_extraction": "DocumentExtractionOperations.append appends documents after confirmation",
    "Connector.mount": "ConnectorOperations.mount mounts or changes the connector's scope in the workspace after confirmation",
    "Connector.unmount": "ConnectorOperations.unmount removes the workspace's mount, deleting unused relation sources, after confirmation",
    "Connector.sync": "ConnectorOperations.sync starts a resync of a connector table after confirmation",
    "Connector.materialise": "ConnectorOperations.materialise stores or updates a selection as a table after confirmation",
    "Connector.copy": "ConnectorOperations.copy copies a mounted file into RootCause after confirmation",
    "Connector.credential_flow": "ConnectorSetupOperations.credentialFlow opens the secure sign-in form after confirmation; it carries no secret",
    "Workspace.register_connector": "ConnectorSetupOperations.register registers a REST API connector without credentials after confirmation",
    "Workspace.move_source": "SourceCommandOperations.move moves a link, creates or renames a folder, or renames a source after confirmation",
    "Workspace.unlink_sources": "SourceCommandOperations.unlink removes source links from the workspace after confirmation",
    "Workspace.share_source": "SourceCommandOperations.share replaces a source's grants after confirmation",
    "Workspace.set_ordering_columns": "SourceCommandOperations.setOrderingColumns sets ordering columns on live connector tables after confirmation",
    "Ontology.apply": "OntologyOperations.apply applies ontology commands after confirmation",
    "Ontology.attach": "OntologyPublicOperations.attachLibrary attaches a Library package after confirmation",
    "Ontology.override_fact": "OntologyPublicOperations.overrideFact changes a column fact after confirmation",
    "Ontology.enrich_location": "OntologyPublicOperations.enrichLocation starts geocoding a location column after confirmation",
    "Ontology.save_as_dataset": "TableOperations.saveAnchorSqlDataset saves an Anchor SQL statement as a dataset after confirmation",
    "workspace": "create=True is refused by the host: a script finds a workspace, it does not make one",
    "Workspace.create_twin": "TwinOperations.create creates the requested twin after confirmation",
    "Twin.delete": "TwinOperations.delete permanently deletes the requested twin after confirmation",
    "Twin.discover": "TwinOperations.discover runs discovery after confirmation",
    "Twin.train": "TwinOperations.train starts training after confirmation",
    "Twin.retrain": "TwinOperations.createVersion and train derive and train a version after confirmation",
    "Twin.new_version": "TwinOperations.createVersion derives a version after confirmation",
    "Twin.set_roles": "TwinOperations.setRoles replaces variable roles after confirmation",
    "Twin.score": "TwinOperations.scoreRows stores a scoring run after confirmation",
    "Twin.score_prediction": "TwinOperations.scoreRows scores a saved prediction after confirmation",
    "Graph.pin": "TwinOperations.patchFixedGraph requires an edge after confirmation",
    "Graph.forbid": "TwinOperations.patchFixedGraph forbids an edge after confirmation",
    "Graph.train": "TwinOperations.train starts training after confirmation",
    "EnvSubset.save": "TwinOperations.createEnvironmentGroup saves membership after confirmation",
    "Group.save": "TwinOperations.createEnvironmentGroup saves membership after confirmation",
    "Group.update": "TwinOperations.updateEnvironmentGroup replaces membership after confirmation",
    "Group.rename": "TwinOperations.updateEnvironmentGroup renames a group after confirmation",
    "Group.delete": "TwinOperations.deleteEnvironmentGroup deletes a group after confirmation",
    "Workspace.create_dataset": "TableOperations.createDataset creates a dataset after confirmation",
    "Workspace.create_dataset_from_plan": "TableOperations.quickBuild saves a planned Quick build as a dataset after confirmation",
    "Workspace.link_sources": "TableOperations.linkSources links sources into the workspace after confirmation",
    "Dataset.update_definition": "TableOperations.updateDataset replaces the recipe definition after confirmation",
    "Dataset.add_step": "RecipeOperations.addStep adds a recipe step after confirmation",
    "Dataset.set_prep_override": "RecipeOperations.setPrepOverride sets a preparation override after confirmation",
    "Dataset.clear_prep_override": "RecipeOperations.clearPrepOverride clears a preparation override after confirmation",
    "Dataset.update_settings": "RecipeOperations.updateSettings changes recipe settings after confirmation",
    "Dataset.set_version_setting": "RecipeOperations.setVersionSetting pins or follows an input version after confirmation",
    "Dataset.build": "RecipeOperations.build freezes a new version after confirmation",
    "Dataset.keep_materialised": "RecipeOperations.keepMaterialised keeps a version's rows after confirmation",
    "Dataset.stop_keeping_materialised": "RecipeOperations.stopKeepingMaterialised releases a version's rows after confirmation",
    "Dataset.archive": "RecipeOperations.archive archives the recipe after confirmation",
    "Dataset.restore": "RecipeOperations.restore restores an archived recipe after confirmation",
    "test_endpoint": "ConnectorOperations.draftExtension sends an anonymous external probe after confirmation",
    "Workspace.cancel_background_run": "JobOperations.cancel requests cancellation of an existing job after confirmation",
    "Connector.test_endpoint": "ConnectorOperations.extension sends a brokered request to the external system after confirmation",
    "Connector.propose_request_binding": "ConnectorOperations.extension proposes a request binding after confirmation; never saves it",
    "Connector.verify_request_binding": "ConnectorOperations.extension sends verification requests after confirmation; never saves the binding",
}

# The permission class of each admitted write, the platform's AppCodePermissionClass
# (code-mode spec CM-FR17). The classes carry tool mode's confirmation levels over
# member by member: long_running became heavy, irreversible became destructive, and
# every other write (mutates_truth, or run unasked) is normal. Only heavy and
# destructive members are named; every other name in KEPT_MUTATIONS is normal.
PERMISSION_CLASSES = ("normal", "heavy", "destructive")
PERMISSION = {
    # Training, pipeline runs, dataset builds and long jobs.
    "Twin.train": "heavy",
    "Graph.train": "heavy",
    "Twin.retrain": "heavy",
    "Twin.discover": "heavy",
    "Dataset.build": "heavy",
    "Connector.materialise": "heavy",
    "Connector.copy": "heavy",
    "Connector.sync": "heavy",
    "Twin.score": "heavy",
    "Twin.score_prediction": "heavy",
    "Workspace.documents_to_dataset": "heavy",
    "Workspace.append_documents_to_extraction": "heavy",
    "Ontology.enrich_location": "heavy",
    # Deletes and other changes that cannot be undone.
    "Twin.delete": "destructive",
    "Group.delete": "destructive",
    "Connector.unmount": "destructive",
}

# Running a simulation (forecast, what-if, sample, explain) is an `execute` access,
# not a write: it stores a run but changes nothing the person owns, so it is never
# classed or asked (the arch lead's ruling, code-mode spec CM-FR17). The members
# that only submit a simulation are therefore not writes here.
EXECUTE_POSTS = {"/workspaces/{}/simulations"}

# POST routes that compute an answer without changing anything the person owns.
# The method alone cannot tell a simulation from a create, and the routes do not
# say, so they are named here by their last segment.
COMPUTE_POSTS = {
    "detect", "detect-tables", "preview", "suggest-schema", "suggest-entity-types",
    "catalog", "graph",      # ontology reads
    "geocode",               # place lookup, nothing stored
    "sample",
    "scenario-from-query",   # turns a question into a scenario, stores nothing
    "query",                 # Anchor SQL
    "preview-query",         # connector SQL preview, nothing stored
    "test",                  # connector credential check
    "browse", "browse_sources", "describe", "estimate",
    "resolve",               # environment and group membership resolution
    "slice",                 # graph slice over a subset of environments
}

# Container protocol a handle answers to, beyond its public names.
PROTOCOL = {"__getitem__", "__iter__", "__len__", "__contains__"}

# Where each name a stub annotation may use is imported from.
IMPORTS = {
    "Callable": "collections.abc", "Iterator": "collections.abc",
    "Any": "typing", "Generic": "typing", "Literal": "typing", "TypeVar": "typing",
    "TypedDict": "typing", "Union": "typing", "NotRequired": "typing_extensions",
}

Route = tuple[str, str, bool]  # (method, /api/v1-relative path, reached through the poller)


@dataclass(frozen=True)
class Scope:
    """Where an expression is read: the function, the class `self` is, the string arguments bound in."""

    fn: griffe.Object
    cls: griffe.Class | None
    bindings: tuple[tuple[str, str], ...] = ()


def call_parameters(fn: griffe.Function, cls: griffe.Class | None) -> list[griffe.Parameter]:
    """The parameters a caller passes: a method's `self` is the binding, not an argument."""
    bound = cls is not None and "staticmethod" not in fn.labels
    return list(fn.parameters)[1 if bound else 0:]


def snake(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name.lstrip("_")).lower()


WIRE_TYPE_MODULES = {"_reading_types", "_public_types"}


class Package:
    """The package, its classes, and the routes each function reaches."""

    def __init__(self, package: griffe.Module) -> None:
        self.package = package
        self.classes: dict[str, griffe.Class] = {}
        for module in [package, *package.modules.values()]:
            for member in module.members.values():
                if isinstance(member, griffe.Class) and not member.is_alias and module.name != "connector_contracts":
                    if member.name in self.classes:
                        # Generated modules each carry the TypeSpec models they reach, so one model can appear twice.
                        if self.classes[member.name].module.name in WIRE_TYPE_MODULES and module.name in WIRE_TYPE_MODULES:
                            continue
                        raise SystemExit(f"Two classes named {member.name}; the surface keys classes by name")
                    self.classes[member.name] = member
        # Generated wire models cross as values, never as host handles.
        self.value_classes = {
            name for name, cls in self.classes.items()
            if cls.module.name in WIRE_TYPE_MODULES or any(str(base) in {"TypedDict", "typing.TypedDict"} for base in cls.bases)
        }
        # A class that only subclasses a builtin (a link is a str) crosses as that builtin.
        self.builtin_alias = {
            name: str(cls.bases[0])
            for name, cls in self.classes.items()
            if len(cls.bases) == 1 and str(cls.bases[0]) in {"str", "int", "float", "dict", "list"}
        }
        self.trees: dict[Path, dict[int, ast.FunctionDef]] = {}
        self.memo: dict[tuple, frozenset[Route]] = {}
        self.unresolved: set[str] = set()

    # -- types --------------------------------------------------------------

    def class_of(self, annotation: object) -> griffe.Class | None:
        """The first package class an annotation names: `Source | None` is a Source."""
        for name in re.findall(r"[A-Za-z_]\w*", str(annotation or "")):
            if name in self.classes and name not in self.builtin_alias and name not in self.value_classes:
                return self.classes[name]
        return None

    def member(self, cls: griffe.Class, name: str, after: griffe.Class | None = None) -> griffe.Object | None:
        """`name` on `cls` or the first base that has it; `after` skips up the MRO, as super() does."""
        chain = [cls, *cls.mro()]
        if after is not None:
            chain = chain[[c.path for c in chain].index(after.path) + 1:]
        for owner in chain:
            found = owner.members.get(name)
            if found is not None and not found.is_alias:
                return found
        return None

    def module_member(self, module: griffe.Module, name: str) -> griffe.Object | None:
        found = module.members.get(name)
        if found is not None and found.is_alias:
            try:
                found = found.final_target
            except (griffe.AliasResolutionError, griffe.CyclicAliasError):
                return None
        return found

    def type_of(self, expr: ast.expr, scope: Scope, depth: int = 0) -> griffe.Class | None:
        """The package class an expression evaluates to, as far as names and annotations say."""
        if depth > 8:
            return None
        if isinstance(expr, ast.Name):
            if expr.id == "self":
                return scope.cls
            value = self.locals(scope).get(expr.id)
            if value is not None:
                return self.type_of(value, scope, depth + 1)
            for param in getattr(scope.fn, "parameters", []):
                if param.name == expr.id:
                    return self.class_of(param.annotation)
            return None
        if isinstance(expr, ast.Attribute):
            owner = self.type_of(expr.value, scope, depth + 1)
            found = self.member(owner, expr.attr) if owner else None
            if isinstance(found, griffe.Attribute):
                if found.annotation is not None or "property" in found.labels:
                    return self.class_of(found.annotation)
                init = self.member(owner, "__init__")
                if found.value is not None and isinstance(init, griffe.Function):
                    value = ast.parse(str(found.value), mode="eval").body
                    return self.type_of(value, Scope(init, owner), depth + 1)
            return None
        if isinstance(expr, ast.Call):
            target = self.callee(expr.func, scope)
            if target is None:
                return None
            obj, _cls = target
            return obj if isinstance(obj, griffe.Class) else self.class_of(obj.returns)
        return None

    # -- source -------------------------------------------------------------

    def definition(self, obj: griffe.Object) -> ast.FunctionDef:
        path = Path(obj.filepath)
        if path not in self.trees:
            tree = ast.parse(path.read_text())
            # griffe numbers a decorated function from its first decorator or its def line.
            self.trees[path] = {
                line: node
                for node in ast.walk(tree)
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                for line in [node.lineno, *(d.lineno for d in node.decorator_list)]
            }
        return self.trees[path][obj.lineno]

    def locals(self, scope: Scope) -> dict[str, ast.expr]:
        """Each local name's first assignment in the function."""
        found: dict[str, ast.expr] = {}
        for node in ast.walk(self.definition(scope.fn)):
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                found.setdefault(node.targets[0].id, node.value)
        return found

    def callee(self, func: ast.expr, scope: Scope) -> tuple[griffe.Object, griffe.Class | None] | None:
        """What a call reaches: a function (with the class `self` will be) or a class being built."""
        obj: griffe.Object | None = None
        cls: griffe.Class | None = None
        if isinstance(func, ast.Name):
            obj = self.module_member(scope.fn.module, func.id)
        elif isinstance(func, ast.Attribute):
            receiver = func.value
            if isinstance(receiver, ast.Name) and isinstance(self.module_member(scope.fn.module, receiver.id), griffe.Module):
                obj = self.module_member(self.module_member(scope.fn.module, receiver.id), func.attr)
            elif isinstance(receiver, ast.Call) and isinstance(receiver.func, ast.Name) and receiver.func.id == "super":
                cls = scope.cls
                defining = scope.fn.parent if isinstance(scope.fn.parent, griffe.Class) else None
                obj = self.member(cls, func.attr, after=defining) if cls else None
            else:
                cls = self.type_of(receiver, scope)
                obj = self.member(cls, func.attr) if cls else None
        if isinstance(obj, griffe.Class) and obj.path.startswith("rootcause."):
            return obj, obj
        if isinstance(obj, griffe.Function) and obj.path.startswith("rootcause."):
            return obj, cls
        return None

    # -- paths --------------------------------------------------------------

    def template(self, expr: ast.expr, scope: Scope) -> str:
        """A path expression as a route: literals kept, everything else a {placeholder}."""
        if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
            return expr.value
        if isinstance(expr, ast.JoinedStr):
            return "".join(
                part.value if isinstance(part, ast.Constant) else self.template(part.value, scope)
                for part in expr.values
            )
        if isinstance(expr, ast.Name) and expr.id in dict(scope.bindings):
            return dict(scope.bindings)[expr.id]
        if isinstance(expr, ast.Call):
            if isinstance(expr.func, ast.Name) and expr.func.id == "quote" and expr.args:
                return self.template(expr.args[0], scope)
            target = self.callee(expr.func, scope)
            if target and isinstance(target[0], griffe.Function):
                body = [s for s in self.definition(target[0]).body if not isinstance(s, ast.Expr)]
                if len(body) == 1 and isinstance(body[0], ast.Return) and body[0].value is not None:
                    return self.template(body[0].value, Scope(target[0], target[1]))
        return "{" + self.placeholder(expr, scope) + "}"

    def placeholder(self, expr: ast.expr, scope: Scope) -> str:
        if isinstance(expr, ast.Name):
            return expr.id.lstrip("_")
        if isinstance(expr, ast.Attribute):
            if expr.attr == "id":
                owner = self.type_of(expr.value, scope)
                return f"{snake(owner.name)}_id" if owner else "id"
            return expr.attr.lstrip("_")
        return re.sub(r"\W+", "_", ast.unparse(expr)).strip("_")

    def path(self, expr: ast.expr, scope: Scope) -> str:
        path = self.template(expr, scope)
        if not path.startswith(API_PREFIX + "/"):
            self.unresolved.add(f"{scope.fn.path}: {ast.unparse(expr)}")
        return path.removeprefix(API_PREFIX)

    # -- routes -------------------------------------------------------------

    def routes(self, fn: griffe.Object, cls: griffe.Class | None, bindings: tuple = ()) -> frozenset[Route]:
        """Every route `fn` can reach, through the calls and property reads it makes."""
        key = (fn.path, cls.path if cls else None, bindings)
        if key in self.memo:
            return self.memo[key]
        self.memo[key] = frozenset()  # a recursive call adds nothing new
        scope = Scope(fn, cls, bindings)
        found: set[Route] = set()
        for node in ast.walk(self.definition(fn)):
            if isinstance(node, ast.Call):
                found |= self.call_routes(node, scope)
            elif isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
                owner = self.type_of(node.value, scope)
                prop = self.member(owner, node.attr) if owner else None
                if isinstance(prop, griffe.Attribute) and "property" in prop.labels:
                    found |= self.routes(prop, owner)
        self.memo[key] = frozenset(found)
        return self.memo[key]

    def call_routes(self, call: ast.Call, scope: Scope) -> set[Route]:
        func = call.func
        method = call.args[0] if call.args else None
        if (
            isinstance(func, ast.Attribute)
            and func.attr in {"request", "request_bytes"}
            and isinstance(method, ast.Constant)
            and method.value in HTTP_METHODS
        ):
            return {(method.value, self.path(call.args[1], scope), False)}
        target = self.callee(func, scope)
        if target is None:
            return set()
        obj, cls = target
        if isinstance(obj, griffe.Class):
            obj = self.member(obj, "__init__")
            if not isinstance(obj, griffe.Function) or not obj.path.startswith("rootcause."):
                return set()
        if obj.path == POLLER:
            return {("GET", self.path(call.args[1], scope), True)}
        params = [p.name for p in call_parameters(obj, cls)]
        arguments = {**dict(zip(params, call.args)), **{k.arg: k.value for k in call.keywords if k.arg}}
        # Only string arguments are bound: they are what a callee can splice into a path.
        bindings = tuple(sorted(
            (name, self.template(value, scope))
            for name, value in arguments.items()
            if isinstance(value, ast.JoinedStr)
            or (isinstance(value, ast.Constant) and isinstance(value.value, str))
            or (isinstance(value, ast.Name) and value.id in dict(scope.bindings))
        ))
        return set(self.routes(obj, cls, bindings))


# -- the surface --------------------------------------------------------------


def sandbox_type(pkg: Package, annotation: object) -> str:
    text = str(annotation)
    text = re.sub(r"\b(?:pd\.)?DataFrame\b", "list[dict[str, Any]]", text)
    for name, builtin in pkg.builtin_alias.items():
        text = re.sub(rf"\b{name}\b", builtin, text)
    # `DataFrame | list[dict]` is one type in the sandbox: keep each union member once.
    members, depth, start = [], 0, 0
    for i, char in enumerate(text):
        depth += {"[": 1, "]": -1}.get(char, 0)
        if char == "|" and depth == 0:
            members.append(text[start:i].strip())
            start = i + 1
    members.append(text[start:].strip())
    return " | ".join(dict.fromkeys(members))


def sandbox_return(pkg: Package, annotation: object, cls: griffe.Class | None = None) -> str:
    if re.search(r"\bDataFrame\b", str(annotation)):
        return "records"
    if pkg.class_of(annotation):
        return "handle"
    # A generic class's own type parameter is its element, and the package's
    # only generic (a collection) holds SDK objects.
    parameters = {name for base in (cls.bases if cls else []) for name in re.findall(r"Generic\[(\w+)\]", str(base))}
    return "handle" if parameters & set(re.findall(r"\w+", str(annotation))) else "value"


def exclusion(qualified: str, fn: griffe.Function, params: list[griffe.Parameter]) -> str | None:
    """Why `fn` cannot run in the sandbox, or None when it can."""
    if any(re.search(r"(?:^|_)(?:credentials?|password|secret|token|api_key)(?:$|_)", p.name) for p in params):
        return "credentials belong to the host; a script never holds them"
    for key in (qualified, fn.name):
        if key in EXCLUDED:
            return EXCLUDED[key]
    if fn.returns is None:
        return "has no return annotation, so nothing says how its result would cross"
    returns = str(fn.returns)
    if returns == "NoReturn":
        return "always raises; it only points old code at its replacement"
    annotations = [str(p.annotation) for p in params if p.annotation is not None]
    if any(re.search(r"\bPath\b", text) for text in [*annotations, returns]):
        return "reads or writes local files, and a script has no filesystem"
    if any(re.fullmatch(r"(?:pd\.)?DataFrame", text) for text in annotations):
        return "takes a DataFrame, which a script cannot build"
    if re.search(r"\bbytes\b", returns):
        return "returns raw bytes"
    return None


def describe(pkg: Package, fn: griffe.Function, cls: griffe.Class | None) -> dict:
    params = call_parameters(fn, cls)
    routes = pkg.routes(fn, cls)
    return {
        "params": [
            {
                "name": p.name,
                "type": None if p.annotation is None else sandbox_type(pkg, p.annotation),
                "default": None if p.default is None else str(p.default),
                "kind": p.kind.name,
                # By the SDK's naming: `*_id`, `needle` and `name_or_id` name an asset.
                "asset_id": p.name.endswith("_id") or p.name in {"needle", "name_or_id"},
                # A URL argument is one the platform calls out to.
                "egress": p.name.endswith("_url"),
            }
            for p in params
        ],
        "returns": sandbox_type(pkg, fn.returns),
        "routes": sorted({(m, p) for m, p, _ in routes}),
        "mutates": any(mutates(m, p) for m, p, _ in routes),
        "long_running": any(polled for _, _, polled in routes),
        "sandbox_return": sandbox_return(pkg, fn.returns, cls),
    }


def mutates(method: str, path: str) -> bool:
    permission = recipe_permission(method, path)
    if permission is not None:
        return permission["access"] != "read"
    if method == "GET":
        return False
    if method == "POST" and re.sub(r"\{[^{}]+\}", "{}", path) in EXECUTE_POSTS:
        return False
    return not (method == "POST" and path.rsplit("/", 1)[-1] in COMPUTE_POSTS)


def recipe_permission(method: str, path: str) -> dict | None:
    """Resolve a generated contract row independent of path parameter spelling."""
    route = re.sub(r"\{[^{}]+\}", "{}", f"{method} {API_PREFIX}{path}")
    for template, permission in RECIPE_OPERATIONS.items():
        if re.sub(r"\{[^{}]+\}", "{}", template) == route:
            return permission
    return None


def attribute_type(pkg: Package, attr: griffe.Attribute, cls: griffe.Class) -> str:
    """An attribute's type: its annotation, or the `__init__` parameter or builtin call it is set from."""
    if attr.annotation is not None:
        return sandbox_type(pkg, attr.annotation)
    value = ast.parse(str(attr.value), mode="eval").body if attr.value is not None else None
    if isinstance(value, ast.Constant):
        return type(value.value).__name__
    if isinstance(value, ast.Call) and isinstance(value.func, ast.Name) and value.func.id in {"str", "int", "float", "bool", "list", "dict"}:
        return value.func.id
    init = pkg.member(cls, "__init__")
    built = pkg.type_of(value, Scope(init, cls)) if isinstance(value, ast.Call) and isinstance(init, griffe.Function) else None
    if built is not None:
        return built.name
    if isinstance(value, ast.Name) and isinstance(init, griffe.Function):
        for param in init.parameters:
            if param.name == value.id and param.annotation is not None:
                return sandbox_type(pkg, param.annotation)
    return "Any"


def class_members(cls: griffe.Class) -> dict[str, griffe.Object]:
    """Public members, inherited ones included: a handle answers to its whole MRO."""
    merged: dict[str, griffe.Object] = {}
    for owner in [*reversed(cls.mro()), cls]:
        for name, member in owner.members.items():
            if not member.is_alias and (not name.startswith("_") or name in PROTOCOL):
                merged[name] = member
    return merged


def build_surface(pkg: Package) -> dict:
    # Read the way CI's build job pins it, so a tag's version lands here too (and tomllib needs 3.11).
    version = re.search(r'^version = "(.+)"', (REPO_ROOT / "pyproject.toml").read_text(), re.MULTILINE).group(1)
    surface: dict = {"sdk_version": version, "functions": {}, "classes": {}, "excluded": {}, "notes": dict(KEPT_MUTATIONS)}
    queue: list[griffe.Class] = []

    def reach(*annotations: object) -> None:
        for annotation in annotations:
            for name in re.findall(r"[A-Za-z_]\w*", str(annotation or "")):
                if name in pkg.classes and name not in pkg.builtin_alias and name not in pkg.value_classes:
                    queue.append(pkg.classes[name])

    def add(qualified: str, fn: griffe.Function, cls: griffe.Class | None) -> dict | None:
        params = call_parameters(fn, cls)
        reason = exclusion(qualified, fn, params)
        entry = None if reason else describe(pkg, fn, cls)
        if entry and entry["mutates"] and qualified not in KEPT_MUTATIONS:
            reason = "writes are excluded unless named with a published operation and a confirmation reason"
        if reason:
            surface["excluded"][qualified] = reason
            return None
        if entry["mutates"]:
            entry["permission"] = PERMISSION.get(qualified, "normal")
        reach(fn.returns, *(p.annotation for p in params))
        return entry

    shadowed = package_functions(pkg.package)
    for name in pkg.package.exports or []:
        fn = pkg.module_member(pkg.package, str(name))
        if isinstance(fn, griffe.Module):
            fn = shadowed.get(str(name))
        if isinstance(fn, griffe.Function) and not fn.name.startswith("_"):
            entry = add(fn.name, fn, None)
            if entry:
                surface["functions"][fn.name] = entry

    while queue:
        cls = queue.pop()
        if cls.name in surface["classes"]:
            continue
        methods: dict = {}
        attributes: dict = {}
        surface["classes"][cls.name] = {"methods": methods, "attributes": attributes}
        for name, member in class_members(cls).items():
            if isinstance(member, griffe.Function) and name != "__init__":
                entry = add(f"{cls.name}.{name}", member, cls)
                if entry:
                    methods[name] = entry
            elif isinstance(member, griffe.Attribute):
                qualified = f"{cls.name}.{name}"
                if qualified in EXCLUDED:
                    surface["excluded"][qualified] = EXCLUDED[qualified]
                    continue
                kind = member.annotation if "property" in member.labels else attribute_type(pkg, member, cls)
                reach(kind)
                attributes[name] = {
                    "type": sandbox_type(pkg, kind),
                    "sandbox_return": sandbox_return(pkg, kind, cls),
                    "routes": sorted({(m, p) for m, p, _ in pkg.routes(member, cls)}) if "property" in member.labels else [],
                }
    return sort_surface(surface)


def permission_problems(surface: dict) -> list[str]:
    """Why the surface's permission classes cannot ship: a write with no class or one outside
    the vocabulary, a read with a class, or a PERMISSION name that is not a written member."""
    members = {name: entry for name, entry in surface["functions"].items()}
    for cls, entry in surface["classes"].items():
        members.update({f"{cls}.{name}": method for name, method in entry["methods"].items()})
    problems = []
    for name, entry in sorted(members.items()):
        permission = entry.get("permission")
        if entry["mutates"] and permission not in PERMISSION_CLASSES:
            problems.append(f"{name} writes but has no permission class in {PERMISSION_CLASSES}: {permission!r}")
        if not entry["mutates"] and permission is not None:
            problems.append(f"{name} does not write but carries the permission class {permission!r}")
    for name, permission in sorted(PERMISSION.items()):
        if permission not in PERMISSION_CLASSES:
            problems.append(f"PERMISSION names {name} with {permission!r}, outside {PERMISSION_CLASSES}")
        elif not members.get(name, {}).get("mutates"):
            problems.append(f"PERMISSION names {name}, which is not a write in the surface")
    return problems


def sort_surface(surface: dict) -> dict:
    surface["functions"] = dict(sorted(surface["functions"].items()))
    surface["excluded"] = dict(sorted(surface["excluded"].items()))
    surface["classes"] = {
        name: {kind: dict(sorted(members.items())) for kind, members in entry.items()}
        for name, entry in sorted(surface["classes"].items())
    }
    return json.loads(json.dumps(surface))  # tuples become lists, as the file has them


# -- the stub -----------------------------------------------------------------


def stub_signature(name: str, entry: dict, method: bool) -> str:
    params = entry["params"]
    parts = ["self"] if method else []
    star = any(p["kind"] == "var_positional" for p in params)
    for i, param in enumerate(params):
        kind = param["kind"]
        if kind == "keyword_only" and not star:
            parts.append("*")
            star = True
        prefix = {"var_positional": "*", "var_keyword": "**"}.get(kind, "")
        annotation = f": {param['type']}" if param["type"] else ""
        default = " = ..." if param["default"] is not None and not prefix else ""
        parts.append(f"{prefix}{param['name']}{annotation}{default}")
        if kind == "positional_only" and (i + 1 == len(params) or params[i + 1]["kind"] != "positional_only"):
            parts.append("/")
    return f"def {name}({', '.join(parts)}) -> {entry['returns']}: ..."


def type_variables(pkg: Package) -> dict[str, str]:
    """Module-level TypeVar definitions, which generic annotations in the surface lean on."""
    found: dict[str, str] = {}
    for module in [pkg.package, *pkg.package.modules.values()]:
        for name, member in module.members.items():
            if isinstance(member, griffe.Attribute) and not member.is_alias and str(member.value).startswith("TypeVar("):
                found[name] = f"{name} = {member.value}"
    return found


def build_stub(pkg: Package, surface: dict) -> str:
    value_types = (REPO_ROOT / "rootcause" / "_reading_types.py").read_text().replace("from __future__ import annotations\n", "")
    wire = (REPO_ROOT / "rootcause" / "_ontology_contracts.py").read_text()
    body: list[str] = [value_types, *(ast.get_source_segment(wire, node) for node in ast.parse(wire).body if isinstance(node, ast.Assign))]
    for name, entry in surface["functions"].items():
        body.append(stub_signature(name, entry, method=False))
    body += [
        "",
        "class AskDeclined(PermissionError): ...",
        "class AskTimedOut(TimeoutError): ...",
    ]
    if "_Fields" in pkg.classes:
        fields_cls = pkg.classes["_Fields"]
        body += ["", "", "class _Fields:"]
        for method_name, member in sorted(class_members(fields_cls).items()):
            if isinstance(member, griffe.Function) and method_name != "__init__":
                body.append(f"    {stub_signature(method_name, describe(pkg, member, fields_cls), method=True)}")
        body += ["", "fields: _Fields"]
    for name, entry in surface["classes"].items():
        generic = next((str(b) for b in pkg.classes[name].bases if str(b).startswith("Generic[")), None)
        body += ["", "", f"class {name}({generic}):" if generic else f"class {name}:"]
        lines = [f"    {attr}: {info['type']}" for attr, info in entry["attributes"].items()]
        lines += [f"    {stub_signature(method, info, method=True)}" for method, info in entry["methods"].items()]
        body += lines or ["    ..."]
    text = "\n".join(body)
    variables = [line for name, line in type_variables(pkg).items() if re.search(rf"\b{name}\b", text)]
    used = [name for name in IMPORTS if re.search(rf"\b{name}\b", "\n".join([*variables, text]))]
    imports = [
        f"from {module} import {', '.join(sorted(n for n in used if IMPORTS[n] == module))}"
        for module in sorted({IMPORTS[n] for n in used})
    ]
    header = [
        "# Generated by scripts/generate_sandbox_surface.py from the rootcause package. Do not edit.",
        '"""The rootcause SDK as a sandboxed script sees it: tables arrive as records."""',
        "",
        *imports,
        "",
        *variables,
        "",
    ]
    contracts = (REPO_ROOT / "rootcause" / "_recipe_contracts.py").read_text().replace("from typing_extensions import", "from typing import")
    wire_types = (REPO_ROOT / "rootcause" / "_public_types.py").read_text().replace("from __future__ import annotations\n", "")
    connector_types = (REPO_ROOT / "rootcause" / "connector_contracts.py").read_text().replace("from __future__ import annotations\n", "")
    return "\n".join(header) + "\n" + contracts + "\n" + wire_types + "\n" + connector_types + "\n" + text + "\n"


def build() -> tuple[str, str, Package]:
    pkg = Package(load_package())
    surface = build_surface(pkg)
    return json.dumps(surface, indent=2) + "\n", build_stub(pkg, surface), pkg


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="Exit 1 when the committed files differ from a fresh build.")
    args = parser.parse_args()

    surface, stub, pkg = build()
    if pkg.unresolved:
        print("Routes whose path could not be resolved:\n  " + "\n  ".join(sorted(pkg.unresolved)), file=sys.stderr)
        return 1
    problems = permission_problems(json.loads(surface))
    if problems:
        print("Permission classes:\n  " + "\n  ".join(problems), file=sys.stderr)
        return 1
    outputs = {SURFACE: surface, STUB: stub}
    if args.check:
        stale = [str(path.relative_to(REPO_ROOT)) for path, text in outputs.items() if not path.exists() or path.read_text() != text]
        if stale:
            print(f"Stale: {', '.join(stale)}. Run scripts/generate_sandbox_surface.py.", file=sys.stderr)
            return 1
        print("The sandbox surface is up to date.")
        return 0
    for path, text in outputs.items():
        path.write_text(text)
    counts = json.loads(surface)
    methods = sum(len(c["methods"]) for c in counts["classes"].values())
    print(
        f"Wrote {SURFACE.relative_to(REPO_ROOT)} and {STUB.relative_to(REPO_ROOT)}: "
        f"{len(counts['functions'])} functions, {len(counts['classes'])} classes, {methods} methods, "
        f"{len(counts['excluded'])} excluded."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
