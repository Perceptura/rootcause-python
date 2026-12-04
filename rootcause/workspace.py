"""Platform-mode handles: a workspace and the sources, views, and connectors in it."""

import difflib
import math
import time
from collections.abc import Callable, Iterator
from typing import TYPE_CHECKING, Any, Generic, TypeVar, cast
from urllib.parse import quote
from uuid import uuid4

from rootcause import _guard
from rootcause._http import Transport, _poll, expect, poll_job
from rootcause._public_types import (
    ApiCatalog,
    ApiEndpoint,
    BackgroundJob,
    BackgroundJobCancellation,
    BindingVerification,
    ConversationHistory,
    ConversationSearch,
    DatasetRecommendations,
    DatasetSearchItem,
    DocumentationMatch,
    DocumentationPage,
    RequestBinding,
    ResponseSample,
    RestApiProbeConfig,
    WorkspaceSystem,
)
from rootcause._reading_types import (
    AppendResult,
    CreatedTables,
    DetectedDocumentTables,
    DetectedTables,
    DocumentTables,
    EntityTypesSuggestion,
    ExtractionResult,
    Finding,
    PublicDocumentExtractionRequestBody,
    ReadingApplied,
    ReadingPatch,
    ReadingPreview,
    ReadingProposal,
    ReadingView,
    SchemaSuggestion,
    TableToCreate,
)
from rootcause._recipe_contracts import (
    BuilderAnchor,
    BuilderSpec,
    BuildResponse,
    ContainerVersionSetting,
    ContainerVersionSettingBody,
    CreateChecked,
    DatasetDocument,
    Draft,
    HoldersResponse,
    JobStatus,
    LinkSourcesResult,
    OnStale,
    Operation,
    PlanResponse,
    PrepareRowsResponse,
    PrepOverride,
    PreviewResponse,
    PublicDatasetUpdate,
    PublicRecipeSource,
    QuickBuildResponse,
    RecipeState,
    SettingsPatchBody,
    SliceResponse,
    StaleCheck,
    TableQueryResponse,
    TableStateRecord,
    TimeRange,
    TraceResponse,
    VersionPage,
)
from rootcause.connector_contracts import (
    ConnectorBrowsePage,
    ConnectorCredentialFlow,
    ConnectorEstimate,
    ConnectorHealth,
    ConnectorMount,
    ConnectorPreview,
    ConnectorRegistered,
    ConnectorRelation,
    ConnectorRun,
    ConnectorSelection,
    ConnectorUnmounted,
    MaterialiseMode,
    MountedFileCopy,
    MoveCommandResult,
    OrderingColumnChoice,
    PublicMoveCommand,
    PublicShareCommand,
    PublicShareResult,
    SetOrderingColumnsResult,
    SourceCatalogPage,
    SourceCatalogView,
    UnlinkCommandResult,
    WriteMode,
)
from rootcause.errors import (
    InvalidArgumentError,
    MalformedResponseError,
    NotFoundInWorkspaceError,
    RootCauseError,
)
from rootcause.ontology import Ontology
from rootcause.results import ScoreResult, SimulationResult
from rootcause.twin import Twin

if TYPE_CHECKING:
    import pandas as pd

    from rootcause._links import PlatformLink


_T = TypeVar("_T")


class _Collection(Generic[_T]):
    """Name-or-id addressable collection over a list endpoint, with live completions."""

    kind = "object"

    def __init__(self, fetch: Callable[[], list[dict[str, Any]]], wrap: Callable[[dict[str, Any]], _T]) -> None:
        self._fetch = fetch
        self._wrap = wrap

    def _docs(self) -> list[dict[str, Any]]:
        return self._fetch()

    def to_frame(self) -> "pd.DataFrame":
        import pandas as pd

        rows = [
            {"id": doc.get("id") or doc.get("_id"), "name": doc.get("name")}
            for doc in self._docs()
        ]
        return pd.DataFrame(rows, columns=["id", "name"])

    def __iter__(self) -> Iterator[_T]:
        return (self._wrap(doc) for doc in self._docs())

    def __len__(self) -> int:
        return len(self._docs())

    def __getitem__(self, needle: str) -> _T:
        docs = self._docs()
        for doc in docs:
            if needle in (doc.get("id"), doc.get("_id"), doc.get("name")):
                return self._wrap(doc)
        lowered = needle.lower()
        for doc in docs:
            if str(doc.get("name", "")).lower() == lowered:
                return self._wrap(doc)
        names = [str(doc.get("name")) for doc in docs if doc.get("name")]
        raise NotFoundInWorkspaceError(self.kind, needle, difflib.get_close_matches(needle, names, n=5))

    def get(self, needle: str, default: _T | None = None) -> _T | None:
        try:
            return self[needle]
        except NotFoundInWorkspaceError:
            return default

    def _ipython_key_completions_(self) -> list[str]:
        return [str(doc.get("name")) for doc in self._docs() if doc.get("name")]

    def __repr__(self) -> str:
        names = self._ipython_key_completions_()
        preview = ", ".join(names[:8]) + ("…" if len(names) > 8 else "")
        return f"<{len(names)} {self.kind}s: {preview}>"


class Source:
    """An ingested data source — raw rows as imported."""

    def __init__(self, transport: Transport, workspace_id: str, doc: dict[str, Any]) -> None:
        self._transport = transport
        self._workspace_id = workspace_id
        self.doc = doc

    def delete(self, *, force: bool = False) -> None:
        """Delete this source and every source derived from it. Requires the `sources:delete` scope.

        Refused while a twin was trained on any of them — those twins would keep
        their ids and lose their history, backtests and any relink target — and
        refused while the source is shared into other workspaces, since deleting
        it removes it from those too. Both errors say what blocks it.

        Args:
            force: Delete through both refusals.
        """
        self._transport.request("DELETE", self._path(), params={"force": "true"} if force else None)

    def link(self) -> "PlatformLink":
        """The source's detail page on the platform, as a clickable URL."""
        from rootcause._links import workspace_link

        return workspace_link(self._transport, self._workspace_id, f"/sources/{self.id}")

    @property
    def id(self) -> str:
        return str(self.doc.get("id") or self.doc.get("_id"))

    @property
    def name(self) -> str:
        return str(self.doc.get("name", self.id))

    @property
    def read_mode(self) -> str:
        """How this source is read: `"direct_query"`, `"snapshot"`, or `"unknown"`.

        A direct-query source is read from its origin database on every query, so its rows are
        always current, every read costs a remote scan subject to that database's statement
        timeout, and no row count is recorded. A snapshot is a stored copy, which changes only
        when it is synced.

        `"unknown"` means the platform did not say. Direct query predates the field, so a server
        that does not send it can still hold sources of either kind, and calling those snapshots
        would be a guess that is wrong exactly where it matters.
        """
        mode = self.doc.get("readMode")
        return str(mode) if mode else "unknown"

    @property
    def direct_query(self) -> dict[str, Any] | None:
        """The settings a direct-query source is read with, or `None` where it is a snapshot or
        the platform did not say — check [`read_mode`](#read_mode) to tell those two apart.

        `orderingColumn` is what the rows are paged by, and `statementTimeoutSeconds` and
        `maxRowsScanned` are the caps a wide query has to stay inside.
        """
        settings = self.doc.get("directQuery")
        return dict(settings) if isinstance(settings, dict) else None

    @property
    def dropped_columns(self) -> list[dict[str, str]]:
        """Columns the remote has that this source does not, because the platform has no type for
        them. Only ever non-empty on a source just created over an object store."""
        return list(self.doc.get("droppedColumns") or [])

    def _path(self) -> str:
        return f"/api/v1/workspaces/{self._workspace_id}/sources/{self.id}"

    def get_reading(self, *, document_version_id: str | None = None) -> ReadingView:
        """Read the stored parsing settings, findings and a raw file sample.

        Args:
            document_version_id: Kept file version to sample; omit for the reading's file.

        Returns:
            The reading, its revision, complete override state and column matches.

        Raises:
            RootCauseError: The source is inaccessible or has no stored reading.

        Examples:
            >>> view = ws.sources["Sales"].get_reading()
        """
        return self._transport.request("GET", f"/api/v1/readings/{self.id}", params={
            "workspaceId": self._workspace_id,
            **({"documentVersionId": document_version_id} if document_version_id is not None else {}),
        })

    def preview_reading(self, overrides: ReadingPatch) -> ReadingPreview:
        """Try a complete override state on a bounded sample without storing it.

        Args:
            overrides: Full state, starting from get_reading()['state']; omitted fields
                follow detection and an empty columns list clears column overrides.

        Returns:
            Output columns, sample rows, cell outcomes, findings and changed fields.

        Raises:
            RootCauseError: The source is inaccessible or the reading is invalid.

        Examples:
            >>> preview = source.preview_reading(source.get_reading()["state"])
        """
        return self._transport.request("POST", f"/api/v1/readings/{self.id}/preview", json_body={
            "workspaceId": self._workspace_id, "overrides": overrides,
        })

    def apply_reading(self, overrides: ReadingPatch, *, expected_revision: int) -> ReadingApplied:
        """Replace the override state and read the kept files into a new data version.

        Args:
            overrides: Complete state previously previewed, including retained overrides.
            expected_revision: Reading revision returned by get_reading(). A stale
                revision is refused, so another person's changes cannot be lost.

        Returns:
            New data version, reading revision, status and findings.

        Raises:
            RootCauseError: Write access is missing, the revision changed or apply failed.

        Examples:
            >>> view = source.get_reading()
            >>> applied = source.apply_reading(view["state"], expected_revision=view["reading"]["revision"])
        """
        return self._transport.request("POST", f"/api/v1/readings/{self.id}/apply", json_body={
            "workspaceId": self._workspace_id, "overrides": overrides, "expectedRevision": expected_revision,
        })

    def redetect_reading(self, document_version_id: str, *, expected_revision: int) -> ReadingApplied:
        """Detect a changed kept file and make its next reading and data version.

        Column overrides follow their matches; unmatched overrides remain as findings.

        Args:
            document_version_id: Kept version of this table's document to detect.
            expected_revision: Reading revision observed before choosing the file.

        Returns:
            New data version, reading revision, status and findings.

        Raises:
            RootCauseError: Access is refused, the revision changed or the file is invalid.

        Examples:
            >>> applied = source.redetect_reading("file-v2", expected_revision=3)
        """
        return self._transport.request("POST", f"/api/v1/readings/{self.id}/redetect", json_body={
            "workspaceId": self._workspace_id, "documentVersionId": document_version_id,
            "expectedRevision": expected_revision,
        })

    def detect_tables(self, *, document_version_id: str | None = None, patch: ReadingPatch | None = None) -> DetectedTables:
        """Find table proposals in a CSV, workbook or other kept file.

        Args:
            document_version_id: File version to detect; omit for the newest.
            patch: Optional decode, region or layout to detect under, such as a sheet range.

        Returns:
            Proposals with their reading specs and both table and document findings.

        Raises:
            RootCauseError: The source is inaccessible or the file cannot be detected.

        Examples:
            >>> proposals = ws.sources["Workbook"].detect_tables()["readings"]
        """
        return self._transport.request("POST", "/api/v1/readings/detect", json_body={
            "workspaceId": self._workspace_id, "sourceId": self.id,
            **({"documentVersionId": document_version_id} if document_version_id is not None else {}),
            **({"patch": patch} if patch is not None else {}),
        })

    def preview_table(self, proposal: ReadingProposal, *, document_version_id: str | None = None) -> ReadingPreview:
        """Preview a detected table before creating it.

        Args:
            proposal: Proposal returned by detect_tables(), including any intended edits.
            document_version_id: Same file version used for detection.

        Returns:
            Bounded sample rows, columns, findings and cell outcomes; nothing is stored.

        Raises:
            RootCauseError: The source is inaccessible or the proposal cannot be read.

        Examples:
            >>> sample = source.preview_table(source.detect_tables()["readings"][0])
        """
        return self._transport.request("POST", "/api/v1/readings/preview", json_body={
            "workspaceId": self._workspace_id, "sourceId": self.id, "proposal": proposal,
            **({"documentVersionId": document_version_id} if document_version_id is not None else {}),
        })

    def create_tables(self, tables: list[TableToCreate], *, document_version_id: str | None = None) -> CreatedTables:
        """Create the selected tables from proposals, all or none.

        Args:
            tables: Names, detected proposals and optional first overrides for each table.
            document_version_id: Same kept file version used for detection and preview.

        Returns:
            Created table ids, reading revisions, data versions, statuses and findings.

        Raises:
            RootCauseError: Write access is missing or any selected table cannot be read.

        Examples:
            >>> proposal = source.detect_tables()["readings"][0]
            >>> result = source.create_tables([{"name": proposal["name"], "proposal": proposal}])
        """
        return self._transport.request("POST", "/api/v1/readings/tables", json_body={
            "workspaceId": self._workspace_id, "sourceId": self.id, "tables": tables,
            **({"documentVersionId": document_version_id} if document_version_id is not None else {}),
        })

    def document_tables(self) -> DocumentTables:
        """List readable tables in this workspace created from this source's document.

        Returns:
            Table ids, names and stored readings.

        Raises:
            RootCauseError: The source is inaccessible in this workspace.

        Examples:
            >>> tables = ws.sources["Workbook"].document_tables()["tables"]
        """
        return self._transport.request("GET", f"/api/v1/readings/documents/{self.id}", params={"workspaceId": self._workspace_id})

    def inspect_workbook_formulas(self) -> list[Finding]:
        """Read the engine's formula findings for a workbook, including tableless tabs.

        Only supported arithmetic is recomputed. No findings do not prove all formulas correct.

        Returns:
            Distinct formula findings, with cell addresses, counts and coverage details.

        Raises:
            RootCauseError: The workbook is inaccessible or detection fails.

        Examples:
            >>> findings = ws.sources["Workbook"].inspect_workbook_formulas()
        """
        return self.detect_tables()["formulaFindings"]

    @property
    def schema(self) -> "pd.DataFrame":
        import pandas as pd

        envelope = self._transport.request("GET", f"{self._path()}/schema")
        entries = envelope.get("data", envelope)
        if isinstance(entries, dict):
            entries = entries.get("schemaEntries") or entries.get("schema") or []
        return pd.DataFrame(entries)

    def to_frame(self) -> "pd.DataFrame":
        blob = self._transport.request_bytes("GET", f"{self._path()}/export/parquet")
        return _guard.from_parquet(blob, f'source "{self.name}"')

    def extend(self, frame: "pd.DataFrame") -> None:
        """Append new rows to this source. Blocks until the rows are ingested.

        Args:
            frame: Rows to append. The schema must match the source.

        Raises:
            InvalidArgumentError: `frame` is not a usable, non-empty DataFrame.
        """
        content = _guard.to_parquet(_guard.frame(frame))
        self._transport.request(
            "POST",
            f"{self._path()}/extend",
            content=content,
            headers={"Content-Type": "application/octet-stream", "x-filename": f"{self.name}-extend.parquet"},
        )

    def __repr__(self) -> str:
        return f"Source({self.name!r}, id={self.id})"


class Dataset:
    """A derived, queryable dataset built from one or more sources."""

    def __init__(self, transport: Transport, workspace_id: str, doc: dict[str, Any]) -> None:
        self._transport = transport
        self._workspace_id = workspace_id
        self.doc = doc

    def delete(self) -> None:
        """Delete this dataset permanently. Requires the `datasets:delete` scope.

        Twins trained on it keep their fitted models but cannot retrain until
        repointed at another dataset.
        """
        self._transport.request("DELETE", self._path())

    def link(self) -> "PlatformLink":
        """The dataset's page on the platform, as a clickable URL."""
        from rootcause._links import workspace_link

        return workspace_link(self._transport, self._workspace_id, f"/datasets/{self.id}")

    @property
    def id(self) -> str:
        return str(self.doc.get("id") or self.doc.get("_id"))

    @property
    def name(self) -> str:
        return str(self.doc.get("name", self.id))

    def _path(self) -> str:
        return f"/api/v1/workspaces/{self._workspace_id}/datasets/{self.id}"

    @property
    def schema(self) -> "pd.DataFrame":
        """Read the recipe's computed output columns.

        Returns:
            A DataFrame of schema entries with field names and types.
        Raises:
            RootCauseApiError: The dataset is inaccessible or its schema cannot be computed.
        Examples:
            >>> ws.dataset("Orders").schema
        """
        import pandas as pd

        envelope = self._transport.request("GET", f"{self._path()}/schema")
        entries = envelope.get("data", envelope)
        if isinstance(entries, dict):
            entries = entries.get("schemaEntries") or entries.get("schema") or []
        return pd.DataFrame(entries)

    def to_frame(self) -> "pd.DataFrame":
        """The rows of the dataset's latest built version (`latestVersionId`), or its latest rows before its first build."""
        version = self.doc.get("latestVersionId")
        params = {"recipeVersionId": version} if version else None
        blob = self._transport.request_bytes("GET", f"{self._path()}/export/parquet", params=params)
        return _guard.from_parquet(blob, f'dataset "{self.name}"')

    def records(self, limit: int = 100, cursor: str | None = None) -> list[dict[str, Any]]:
        """One page of rows as dicts.

        Args:
            limit: Rows per page.
            cursor: The previous page's cursor, to continue from it.

        Returns:
            The page's rows.
        """
        params: dict[str, Any] = {"limit": limit}
        if cursor:
            params["cursor"] = cursor
        envelope = self._transport.request("GET", f"{self._path()}/records", params=params)
        return list(envelope.get("data", []))

    def _recipe_path(self) -> str:
        return f"/api/v1/recipes/{self.id}"

    def draft(self) -> Draft:
        """Explain the authored steps, overrides and derived preparation plan.

        Returns:
            The current unbuilt definition and ontology revision.
        Raises:
            RootCauseApiError: The recipe is missing or access is refused.
        Examples:
            >>> ws.dataset("Orders").draft()["plan"]
        """
        return cast(Draft, self._transport.request("GET", f"{self._recipe_path()}/draft"))

    def add_step(self, step: Operation, *, position: int | None = None, idempotency_key: str | None = None) -> RecipeState:
        """Add an authored operation to this recipe.

        Args:
            step: Operation with an id, input sourceId and typed config.
            position: Insertion position; omitted appends the step.
            idempotency_key: Reuse this key when retrying the same command.
        Returns:
            The changed recipe, without building a version.
        Raises:
            RootCauseApiError: The step is invalid, inaccessible or archived.
        Examples:
            >>> ds.add_step({"id": "first", "sourceId": "orders", "config": {"type": "LIMIT", "n": 25}})
        """
        body: dict[str, Any] = {"step": step}
        if position is not None:
            body["position"] = position
        return cast(RecipeState, self._transport.request("POST", f"{self._recipe_path()}/steps", json_body=body, headers={"Idempotency-Key": idempotency_key or str(uuid4())}))

    def update_definition(self, changes: PublicDatasetUpdate) -> DatasetDocument:
        """Save name, sources and operations together under one validation.

        Args:
            changes: Name, description, tags, sources, operations or anchorConceptId.
                A null description or anchorConceptId clears that field.
        Returns:
            The refreshed dataset document, including its public id and name.
        Raises:
            RootCauseApiError: Validation or access refused the update.
        Examples:
            >>> ds.update_definition({"name": "Clean orders"})
        """
        envelope = self._transport.request("PATCH", self._path(), json_body=changes)
        return cast(DatasetDocument, envelope.get("data", envelope))

    def build(self, *, force: bool = False, on_stale: OnStale | None = None, idempotency_key: str | None = None) -> BuildResponse:
        """Build a frozen version, returning a handle when work is still running.

        Args:
            force: Build even if the input digests have not changed.
            on_stale: How to handle stale nested recipes: proceed, rebuild or fail.
            idempotency_key: Reuse this key when retrying this build request.
        Returns:
            A built version or a building response with jobId; inspect it with build_job.
        Raises:
            RootCauseApiError: Access, readiness or a recipe limit refused the build.
        Examples:
            >>> result = ws.dataset("Orders").build()
        """
        body: dict[str, Any] = {"force": force}
        if on_stale is not None:
            body["onStale"] = on_stale
        return cast(BuildResponse, self._transport.request("POST", f"{self._recipe_path()}/build", json_body=body, headers={"Idempotency-Key": idempotency_key or str(uuid4())}))

    def build_job(self, job_id: str) -> JobStatus:
        """Read a build's progress without waiting for it.

        Args:
            job_id: The jobId returned by build.
        Returns:
            Building, complete, cancelled or failed status and its coded problem.
        Raises:
            RootCauseApiError: The job is missing or inaccessible.
        Examples:
            >>> ds.build_job(result["jobId"])
        """
        return cast(JobStatus, self._transport.request("GET", f"/api/v1/recipes/jobs/{job_id}"))

    def versions(self, *, cursor: str | None = None, limit: int | None = None) -> VersionPage:
        """List frozen versions, newest first, preserving the continuation cursor.

        Args:
            cursor: nextCursor from the preceding page.
            limit: Number of versions requested.
        Returns:
            Versions and nextCursor when another page exists.
        Raises:
            RootCauseApiError: The recipe is missing or inaccessible.
        Examples:
            >>> ds.versions(limit=10)["items"]
        """
        params = {key: value for key, value in {"cursor": cursor, "limit": limit}.items() if value is not None}
        return cast(VersionPage, self._transport.request("GET", f"{self._recipe_path()}/versions", params=params))

    def version(self, version_id: str) -> TableStateRecord:
        """Read a frozen version's columns, facts, input receipts and build chain.

        Args:
            version_id: Version id from versions().
        Returns:
            The complete frozen table state.
        Raises:
            RootCauseApiError: The version is missing or inaccessible.
        Examples:
            >>> ds.version("version-id")["columns"]
        """
        return cast(TableStateRecord, self._transport.request("GET", f"/api/v1/recipes/versions/{version_id}"))

    def read_rows(self, version_id: str, columns: list[str] | None = None, *, offset: int = 0, limit: int = 100, entity_filter: dict[str, list[Any]] | None = None, time_range: TimeRange | None = None) -> SliceResponse:
        """Read one page from a frozen version's prepared output.

        Args:
            version_id: Version to read throughout pagination.
            columns: Columns to return; an empty list selects all.
            offset: Row offset, or the preceding nextOffset.
            limit: Requested page size, subject to the server's cap.
            entity_filter: Entity columns and the values to include.
            time_range: Bounds on the version's time axis.
        Returns:
            Rows, fingerprint and nextOffset when more rows remain.
        Raises:
            RootCauseApiError: Access or readiness refused the read.
        Examples:
            >>> ds.read_rows("version-id", ["sales"], limit=50)["rows"]
        """
        body: dict[str, Any] = {"columns": columns or [], "offset": offset, "limit": limit}
        if entity_filter is not None:
            body["entityFilter"] = entity_filter
        if time_range is not None:
            body["timeRange"] = time_range
        return cast(SliceResponse, self._transport.request("POST", f"/api/v1/recipes/versions/{version_id}/slice", json_body=body))

    def prepare_rows(self, version_id: str, output_fingerprint: str | None, rows: list[dict[str, Any]], *, columns: list[str] | None = None, pinned: bool | None = None) -> PrepareRowsResponse:
        """Apply the preparation values a version froze to supplied rows.

        Args:
            version_id: Frozen version whose preparation to apply.
            output_fingerprint: Expected fingerprint, or None for an unpinned request.
            rows: New records keyed by input column name.
            columns: Required input columns; omitted uses all inputs.
            pinned: Require the expected fingerprint when True.
        Returns:
            Prepared rows, rejected rows with registry codes, and changed cells.
        Raises:
            RootCauseApiError: The fingerprint moved, or access or limits refused preparation.
        Examples:
            >>> ds.prepare_rows("version-id", "fingerprint", [{"sales": 12}])
        """
        body: dict[str, Any] = {"rows": rows}
        if output_fingerprint is not None:
            body["outputFingerprint"] = output_fingerprint
        if columns is not None:
            body["columns"] = columns
        if pinned is not None:
            body["pinned"] = pinned
        return cast(PrepareRowsResponse, self._transport.request("POST", f"/api/v1/recipes/versions/{version_id}/prepare-rows", json_body=body))

    def trace_cells(self, version_id: str, columns: list[str] | None = None, *, offset: int = 0, limit: int = 100, entity_filter: dict[str, list[Any]] | None = None, time_range: TimeRange | None = None) -> TraceResponse:
        """Explain which preparation step changed each cell on a page.

        Args:
            version_id: Frozen version to explain.
            columns: Columns to trace; an empty list selects all.
            offset: Row offset within the version.
            limit: Requested page size, subject to the preparation limit.
            entity_filter: Entity columns and the values to include.
            time_range: Bounds on the version's time axis.
        Returns:
            Before/after values, step reasons and the truncation indicator.
        Raises:
            RootCauseApiError: Access, readiness or limits refused the trace.
        Examples:
            >>> ds.trace_cells("version-id", ["sales"])["changes"]
        """
        body: dict[str, Any] = {"columns": columns or [], "offset": offset, "limit": limit}
        if entity_filter is not None:
            body["entityFilter"] = entity_filter
        if time_range is not None:
            body["timeRange"] = time_range
        return cast(TraceResponse, self._transport.request("POST", f"/api/v1/recipes/versions/{version_id}/trace", json_body=body))

    def set_prep_override(self, key: str, value: PrepOverride, *, idempotency_key: str | None = None) -> RecipeState:
        """Patch or disable one derived preparation step without rebuilding.

        Args:
            key: An override key from the draft's preparation plan.
            value: False disables the step; an object patches its settings.
            idempotency_key: Reuse this key for retries of this command.
        Returns:
            The recipe with the override recorded.
        Raises:
            RootCauseApiError: The override is invalid or the recipe cannot be changed.
        Examples:
            >>> ds.set_prep_override("default:CLIP_OUTLIERS:price", False)
        """
        return cast(RecipeState, self._transport.request("PUT", f"{self._recipe_path()}/prep-overrides/{quote(key, safe='')}", json_body={"value": value}, headers={"Idempotency-Key": idempotency_key or str(uuid4())}))

    def clear_prep_override(self, key: str, *, idempotency_key: str | None = None) -> RecipeState:
        """Remove one override so the derived preparation step applies again.

        Args:
            key: Override key to clear.
            idempotency_key: Reuse this key for retries of this command.
        Returns:
            The changed recipe. Existing versions remain frozen.
        Raises:
            RootCauseApiError: The recipe is missing, inaccessible or archived.
        Examples:
            >>> ds.clear_prep_override("default:CLIP_OUTLIERS:price")
        """
        return cast(RecipeState, self._transport.request("DELETE", f"{self._recipe_path()}/prep-overrides/{quote(key, safe='')}", headers={"Idempotency-Key": idempotency_key or str(uuid4())}))

    def update_settings(self, settings: SettingsPatchBody, *, idempotency_key: str | None = None) -> RecipeState:
        """Change rebuild, materialisation and preparation settings.

        Args:
            settings: Public settings patch; omitted fields are preserved. The
                dataset handle supplies the recipe id separately.
            idempotency_key: Reuse this key for retries of this command.
        Returns:
            The changed recipe with its effective settings.
        Raises:
            RootCauseApiError: Settings are invalid or the recipe cannot be changed.
        Examples:
            >>> ds.update_settings({"followMySources": True})
        """
        return cast(RecipeState, self._transport.request("PATCH", f"{self._recipe_path()}/settings", json_body=settings, headers={"Idempotency-Key": idempotency_key or str(uuid4())}))

    def set_version_setting(self, container_id: str, mode: ContainerVersionSettingBody, *, idempotency_key: str | None = None) -> ContainerVersionSetting:
        """Choose the version a downstream recipe reads.

        Args:
            container_id: Id of the downstream reader.
            mode: followLatest or stayOn with versionId; path ids are server-owned.
            idempotency_key: Reuse this key for retries of this command.
        Returns:
            The reader's saved version setting.
        Raises:
            RootCauseApiError: The reader or version is invalid or inaccessible.
        Examples:
            >>> ds.set_version_setting("reader-id", {"mode": "stayOn", "versionId": "v3"})
        """
        return cast(ContainerVersionSetting, self._transport.request("PUT", f"{self._recipe_path()}/containers/{container_id}/version-setting", json_body=mode, headers={"Idempotency-Key": idempotency_key or str(uuid4())}))

    def holders(self, version_id: str) -> HoldersResponse:
        """List the readers that retain a frozen version.

        Args:
            version_id: Frozen version to inspect.
        Returns:
            Holders and their retention reasons.
        Raises:
            RootCauseApiError: The version is missing or inaccessible.
        Examples:
            >>> ds.holders("version-id")["holders"]
        """
        return cast(HoldersResponse, self._transport.request("GET", f"/api/v1/recipes/versions/{version_id}/holders"))

    def check_stale(self, version_id: str) -> StaleCheck:
        """Check whether a version's inputs have moved.

        Args:
            version_id: Frozen version whose freshness to check.
        Returns:
            Freshness state, reasons and current input information.
        Raises:
            RootCauseApiError: The version is missing or inaccessible.
        Examples:
            >>> ds.check_stale("version-id")
        """
        return cast(StaleCheck, self._transport.request("POST", f"/api/v1/recipes/versions/{version_id}/stale", headers={"Idempotency-Key": str(uuid4())}))

    def preview(self, *, sample_rows: int = 100, row_limit: int = 100) -> PreviewResponse:
        """Preview rows after each step without building a version.

        Args:
            sample_rows: Source sample size, bounded by the server.
            row_limit: Maximum output rows per step, bounded by the server.
        Returns:
            Step outputs and diagnostics over the sampled inputs.
        Raises:
            RootCauseApiError: Access, readiness or validation refused the preview.
        Examples:
            >>> ds.preview(sample_rows=50, row_limit=10)
        """
        return cast(PreviewResponse, self._transport.request("POST", f"{self._recipe_path()}/preview", json_body={"sampleRows": sample_rows, "rowLimit": row_limit}))

    def archive(self, *, idempotency_key: str | None = None) -> RecipeState:
        """Archive the recipe while retaining readable versions.

        Args:
            idempotency_key: Reuse this key for retries of this command.
        Returns:
            The archived recipe state.
        Raises:
            RootCauseApiError: The recipe is missing or inaccessible.
        Examples:
            >>> ds.archive()
        """
        return cast(RecipeState, self._transport.request("POST", f"{self._recipe_path()}/archive", headers={"Idempotency-Key": idempotency_key or str(uuid4())}))

    def restore(self, *, idempotency_key: str | None = None) -> RecipeState:
        """Restore an archived recipe so its definition can change again.

        Args:
            idempotency_key: Reuse this key for retries of this command.
        Returns:
            The restored recipe state.
        Raises:
            RootCauseApiError: The recipe is missing or inaccessible.
        Examples:
            >>> ds.restore()
        """
        return cast(RecipeState, self._transport.request("POST", f"{self._recipe_path()}/restore", headers={"Idempotency-Key": idempotency_key or str(uuid4())}))

    def keep_materialised(self, version_id: str, *, idempotency_key: str | None = None) -> HoldersResponse:
        """Retain the materialised output of one version.

        Args:
            version_id: Version whose stored output to retain.
            idempotency_key: Reuse this key for retries of this command.
        Returns:
            The holders retaining this version.
        Raises:
            RootCauseApiError: Access, readiness or storage limits refused the change.
        Examples:
            >>> ds.keep_materialised("version-id")
        """
        return cast(HoldersResponse, self._transport.request("PUT", f"/api/v1/recipes/versions/{version_id}/keep-materialised", headers={"Idempotency-Key": idempotency_key or str(uuid4())}))

    def stop_keeping_materialised(self, version_id: str, *, idempotency_key: str | None = None) -> HoldersResponse:
        """Release this recipe's request to retain a materialised version.

        Args:
            version_id: Version to stop retaining; other holders remain effective.
            idempotency_key: Reuse this key for retries of this command.
        Returns:
            The remaining holders of this version.
        Raises:
            RootCauseApiError: The version is missing or inaccessible.
        Examples:
            >>> ds.stop_keeping_materialised("version-id")
        """
        return cast(HoldersResponse, self._transport.request("DELETE", f"/api/v1/recipes/versions/{version_id}/keep-materialised", headers={"Idempotency-Key": idempotency_key or str(uuid4())}))

    def version_setting(self, container_id: str) -> ContainerVersionSetting:
        """Read which version a downstream reader follows.

        Args:
            container_id: Id of the downstream reader.
        Returns:
            Its followLatest or stayOn setting and pinned version when present.
        Raises:
            RootCauseApiError: The reader is missing or inaccessible.
        Examples:
            >>> ds.version_setting("reader-id")
        """
        return cast(ContainerVersionSetting, self._transport.request("GET", f"{self._recipe_path()}/containers/{container_id}/version-setting"))

    def __repr__(self) -> str:
        return f"Dataset({self.name!r}, id={self.id})"


def _validate_probe(config: RestApiProbeConfig) -> None:
    """Reject fields outside the generated public probe before transport."""
    if config.keys() - RestApiProbeConfig.__annotations__.keys():
        raise InvalidArgumentError(
            "Probe config accepts only request selection and response-shaping fields. "
            "Use the connector credential flow for authentication; headers and stored import state are not accepted."
        )


class Connector:
    """An organisation-level connector to an external system (Snowflake, S3, …)."""

    def __init__(self, transport: Transport, workspace_id: str, doc: dict[str, Any]) -> None:
        self._transport = transport
        self._workspace_id = workspace_id
        self.doc = doc

    @property
    def id(self) -> str:
        return str(self.doc.get("id") or self.doc.get("_id"))

    @property
    def name(self) -> str:
        return str(self.doc.get("name", self.id))

    def api_catalog(self) -> ApiCatalog | None:
        """Read the saved REST endpoint catalog without making an external request.

        Returns:
            The catalog and its typed endpoint entries, or None when none is
            stored. Authentication scheme metadata may be included; credential
            values are never returned.

        Raises:
            RootCauseApiError: The connector is inaccessible. Requires
                `connectors:read` on this connector.

        Examples:
            ```python
            catalog = connector.api_catalog()
            if catalog:
                endpoint = next(e for e in catalog["endpoints"] if e["method"] == "GET")
                print(connector.propose_request_binding(endpoint))
            ```
        """
        result = self._transport.request("GET", f"/api/v1/connectors/{self.id}/catalog")
        return cast(ApiCatalog | None, result.get("catalog"))

    def test_endpoint(self, config: RestApiProbeConfig) -> ResponseSample:
        """Read one response from a saved REST connector without importing it.

        Args:
            config: REST path, non-secret path/query parameters and response
                shaping. Headers and stored import state are rejected. This
                handle supplies the connector id; the broker supplies auth.

        Returns:
            The scrubbed response and candidate record locations with previews.

        Raises:
            InvalidArgumentError: Config contains fields outside the public
                probe contract. The request is not sent.
            RootCauseApiError: The connector is inaccessible or the probe fails.
                Requires `connectors:write`; credentials remain in the broker.

        Examples:
            ```python
            sample = connector.test_endpoint({"type": "REST API", "path": "/items"})
            print(sample["candidates"])
            ```
        """
        _validate_probe(config)
        result = self._transport.request("POST", f"/api/v1/connectors/{self.id}/extensions", json_body={"extension": {"name": "responseSample", "config": {**config, "connectorId": self.id}}}, max_attempts=1)
        return cast(ResponseSample, result["sample"])

    def propose_request_binding(self, endpoint: ApiEndpoint) -> RequestBinding | None:
        """Propose how a catalog endpoint carries time, entity and location.

        Args:
            endpoint: A GET endpoint from the connector's API catalog.

        Returns:
            A candidate binding, or None when the catalog provides no binding.
            The proposal is neither verified nor saved.

        Raises:
            RootCauseApiError: Access or the connector operation is refused.

        Examples:
            ```python
            binding = connector.propose_request_binding(endpoint)
            if binding:
                print(connector.verify_request_binding(endpoint, binding))
            ```
        """
        result = self._transport.request("POST", f"/api/v1/connectors/{self.id}/extensions", json_body={"extension": {"name": "requestBindingPrefill", "endpoint": endpoint}}, max_attempts=1)
        return cast(RequestBinding | None, result.get("binding"))

    def verify_request_binding(self, endpoint: ApiEndpoint, binding: RequestBinding) -> BindingVerification:
        """Verify a proposed request binding against the real API.

        Args:
            endpoint: Endpoint whose parameter names the binding uses.
            binding: Candidate from `propose_request_binding`, or an edited
                proposal based on the endpoint and its sample.

        Returns:
            Verification checks, sample rows and corrections. Nothing is saved.

        Raises:
            RootCauseApiError: The connector or its upstream API refuses the
                probe. Requires `connectors:write` and host confirmation.

        Examples:
            ```python
            receipt = connector.verify_request_binding(endpoint, binding)
            print(receipt["ok"], receipt["checks"])
            ```
        """
        result = self._transport.request("POST", f"/api/v1/connectors/{self.id}/extensions", json_body={"extension": {"name": "requestBindingVerify", "endpoint": endpoint, "binding": binding}}, max_attempts=1)
        return cast(BindingVerification, result["verification"])

    def credential_flow(self) -> ConnectorCredentialFlow:
        """Get the connector's existing secure sign-in form.

        Returns:
            A platform-relative URL for the user to open while signed in. This call
            stores nothing and returns no credential value or invented reference.

        Raises:
            RootCauseError: The caller cannot edit this connector.

        Examples:
            >>> flow = ws.connectors["Metrics"].credential_flow()
            >>> flow["url"]
            '/organisation-id/connectors/connector-id'
        """
        envelope = self._transport.request("POST", f"/api/v1/connectors/{self.id}/credential-flow")
        return cast(ConnectorCredentialFlow, envelope["data"])

    def test(self) -> ConnectorHealth:
        """Check the saved sign-in without exposing credentials.

        Returns:
            Connection health, including a coded error when sign-in needs attention.

        Raises:
            RootCauseError: Access is refused or the platform cannot perform the check.

        Examples:
            >>> ws.connectors["Warehouse"].test()["state"]
            'ready'
        """
        envelope = self._transport.request("POST", f"/api/v1/connectors/{self.id}/test")
        return cast(ConnectorHealth, envelope["data"])

    def browse(self, at: list[str] | None = None, *, cursor: str | None = None, limit: int = 500) -> ConnectorBrowsePage:
        """Read one catalogue page under a path.

        Args:
            at: Catalogue path segments, outermost first; omitted reads the root.
            cursor: Opaque cursor returned by the previous page.
            limit: Page size, from 1 to 2000.

        Returns:
            Entries and the next cursor, when more entries remain.

        Raises:
            RootCauseError: Access, sign-in, the path or the page size is refused.

        Examples:
            >>> page = ws.connectors["Warehouse"].browse(["sales"])
            >>> page["entries"][0]["name"]
            'orders'
        """
        body: dict[str, Any] = {"at": at or [], "limit": limit}
        if cursor is not None:
            body["cursor"] = cursor
        envelope = self._transport.request("POST", f"/api/v1/connectors/{self.id}/browse", json_body=body)
        return cast(ConnectorBrowsePage, envelope["data"])

    def describe(self, at: list[str]) -> ConnectorRelation:
        """Read a relation's columns, keys and catalogue size.

        Args:
            at: Non-empty catalogue path to a relation.

        Returns:
            The relation's declared metadata, with exactness on reported counts.

        Raises:
            RootCauseError: The relation cannot be read by this caller.

        Examples:
            >>> relation = ws.connectors["Warehouse"].describe(["sales", "orders"])
        """
        envelope = self._transport.request("POST", f"/api/v1/connectors/{self.id}/describe", json_body={"at": at})
        return cast(ConnectorRelation, envelope["data"])

    def preview(self, selection: ConnectorSelection, *, limit: int = 50) -> ConnectorPreview:
        """Preview a bounded selection without storing rows.

        Args:
            selection: The connector's typed selection, including its type.
            limit: Maximum rows, from 1 to 1000.

        Returns:
            Columns, display-text cells and the bound that cut the preview, if any.

        Raises:
            RootCauseError: Access or the selection is refused.

        Examples:
            >>> preview = ws.connectors["Lake"].preview({"type": "S3", "path": "sales.csv"})
        """
        envelope = self._transport.request("POST", f"/api/v1/connectors/{self.id}/preview", json_body={"selection": selection, "limit": limit})
        return cast(ConnectorPreview, envelope["data"])

    def estimate(self, *, include: list[list[str]] | None = None, exclude: list[list[str]] | None = None) -> ConnectorEstimate:
        """Estimate the remote work a mount scope would require.

        Args:
            include: Catalogue prefixes to include; empty means all visible prefixes.
            exclude: Prefixes to leave out.

        Returns:
            Counts of remote work and whether the estimate is partial.

        Raises:
            RootCauseError: Access or the scope is refused.

        Examples:
            >>> cost = ws.connectors["Warehouse"].estimate(include=[["sales"]])
        """
        envelope = self._transport.request("POST", f"/api/v1/connectors/{self.id}/estimate", json_body={"include": include or [], "exclude": exclude or []})
        return cast(ConnectorEstimate, envelope["data"])

    def mount(self, *, command_id: str, include: list[list[str]] | None = None, exclude: list[list[str]] | None = None) -> ConnectorMount:
        """Mount or change this connector's scope in this workspace.

        Args:
            command_id: Stable identifier for this command; reuse it for a retry.
            include: Catalogue prefixes to include; empty means all visible prefixes.
            exclude: Prefixes to leave out.

        Returns:
            The mounted scope and its remote-work estimate. No rows are copied.

        Raises:
            RootCauseError: Connector or workspace write access, or the scope, is refused.

        Examples:
            >>> mount = ws.connectors["Warehouse"].mount(command_id="sales-mount-1", include=[["sales"]])
        """
        envelope = self._transport.request("POST", f"/api/v1/connectors/{self.id}/mount", json_body={"workspaceId": self._workspace_id, "commandId": command_id, "include": include or [], "exclude": exclude or []})
        return cast(ConnectorMount, envelope["data"])

    def unmount(self, *, command_id: str) -> ConnectorUnmounted:
        """Remove this workspace's connector mount.

        Removing its last mount deletes the relation sources after checking their
        dependants. This needs full connector access and sources:delete scope;
        connectors still mounted elsewhere retain their sources.

        Args:
            command_id: Stable command identifier, reused for retries.

        Returns:
            Whether a mount was removed and whether another workspace still mounts it.

        Raises:
            RootCauseError: Access or delete scope is missing, or dependent data
                or trained twins prevent removing the mount.

        Examples:
            >>> result = ws.connectors["Warehouse"].unmount(command_id="sales-unmount-1")
        """
        envelope = self._transport.request("POST", f"/api/v1/connectors/{self.id}/unmount", json_body={"workspaceId": self._workspace_id, "commandId": command_id})
        return cast(ConnectorUnmounted, envelope["data"])

    def sync(self, table_id: str, *, command_id: str, accept_schema_change: bool = False) -> ConnectorRun:
        """Resync a connector table in the background.

        Args:
            table_id: Existing table to refresh from this connector.
            command_id: Stable command identifier, reused for retries.
            accept_schema_change: Explicitly accept a changed remote schema.

        Returns:
            The existing pipeline run's identifier and target table; does not wait.

        Raises:
            RootCauseError: Access, the table binding or the schema change is refused.

        Examples:
            >>> run = ws.connectors["Warehouse"].sync("table-id", command_id="sales-sync-1")
        """
        envelope = self._transport.request("POST", f"/api/v1/connectors/{self.id}/sync", json_body={"tableId": table_id, "commandId": command_id, "acceptSchemaChange": accept_schema_change})
        return cast(ConnectorRun, envelope["data"])

    def materialise(self, selection: ConnectorSelection, *, command_id: str, mode: MaterialiseMode = "store", table_id: str | None = None, name: str | None = None, parent_id: str | None = None, write_mode: WriteMode | None = None, key_columns: list[str] | None = None) -> ConnectorRun:
        """Store a selection or update an existing connector table in the background.

        Args:
            selection: Typed connector selection, including its type.
            command_id: Stable command identifier, reused for retries.
            mode: Store, replace, extend, resume or onDemand, as the connector offers.
                Store accepts one file or relation; folder and prefix selections are refused.
            table_id: Existing target for replace, extend or resume.
            name: Name for a new table.
            parent_id: Workspace folder link for a new table.
            write_mode: How extend writes: append or merge.
            key_columns: Columns matched by a merge.

        Returns:
            The background run identifier and target table, without waiting.

        Raises:
            RootCauseError: Access, the selection or the requested mode is refused.

        Examples:
            >>> run = ws.connectors["Lake"].materialise({"type": "S3", "path": "sales.csv"}, name="Sales", command_id="sales-store-1")
        """
        body: dict[str, Any] = {"workspaceId": self._workspace_id, "commandId": command_id, "selection": selection, "mode": mode}
        body.update({key: value for key, value in {"tableId": table_id, "name": name, "parentId": parent_id, "writeMode": write_mode, "keyColumns": key_columns}.items() if value is not None})
        envelope = self._transport.request("POST", f"/api/v1/connectors/{self.id}/materialise", json_body=body)
        return cast(ConnectorRun, envelope["data"])

    def copy(self, table_id: str, *, command_id: str) -> MountedFileCopy:
        """Copy a mounted file into RootCause using its existing reading.

        Args:
            table_id: Mounted file's table identifier.
            command_id: Stable command identifier, reused for retries.

        Returns:
            The copy offer and current state, including its pipeline run when present.
            A file already copied or being copied is returned as it stands.

        Raises:
            RootCauseError: Access is refused or the table is not this connector's mounted file.

        Examples:
            >>> copy = ws.connectors["Lake"].copy("file-table-id", command_id="sales-copy-1")
        """
        envelope = self._transport.request("POST", f"/api/v1/connectors/{self.id}/copies", json_body={"tableId": table_id, "commandId": command_id})
        return cast(MountedFileCopy, envelope["data"])

    def copy_state(self, table_id: str) -> MountedFileCopy:
        """Read a mounted file's copy offer and progress.

        Args:
            table_id: Mounted file's table identifier.

        Returns:
            Current copy state, with real row progress while copying.

        Raises:
            RootCauseError: Access is refused or the mounted file does not exist.

        Examples:
            >>> state = ws.connectors["Lake"].copy_state("file-table-id")["copy"]["state"]
        """
        table_path = quote(table_id, safe="")
        envelope = self._transport.request("GET", f"/api/v1/connectors/{self.id}/copies/{table_path}")
        return cast(MountedFileCopy, envelope["data"])

    def query(self, query: str, *, limit: int = 100, **config: Any) -> "pd.DataFrame":
        """Run custom SQL against the connected database and return sample rows.

        Takes SQL, so it works on PostgreSQL, MySQL, ClickHouse and Snowflake.
        MongoDB selects a database and collection, and the storage connectors
        select a path; on those use `import_table`.

        The authoring loop for custom SQL: nothing is stored, database errors
        come back verbatim.

        Args:
            query: The SQL to run.
            limit: Row cap on the sample that comes back.
            **config: Connector config overrides, for example `database=`,
                `warehouse=`, `schema=`.

        Returns:
            The sample rows as a DataFrame.

        Raises:
            RootCauseError: The external system rejected the query. Its error is
                quoted verbatim.
        """
        import pandas as pd

        envelope = self._transport.request(
            "POST",
            f"/api/v1/connectors/{self.id}/preview-query",
            json_body={"config": {"query": query, **config}, "limit": limit},
        )
        data = envelope.get("data", envelope)
        if not isinstance(data, dict):
            raise MalformedResponseError(f"The query preview answered {type(data).__name__}, not a result payload")
        if not data.get("success", False):
            raise RootCauseError(f"Query preview failed: {data.get('error', 'unknown error')}")
        columns = [c["name"] for c in data.get("columns", [])]
        return pd.DataFrame(data.get("rows", []), columns=columns)

    def import_table(self, table: str, *, name: str | None = None, timeout: float = 3600.0, **config: Any) -> Source:
        """Import one table into the workspace as a new source.

        Args:
            table: Table to import.
            name: Name for the new source. Derived from the table when omitted.
            timeout: Seconds to wait for the import job.
            **config: Connector config overrides, for example `database=`,
                `schema=`.

        Returns:
            The new [`Source`](#source).
        """
        return self.run_import({"table": table, **config}, dataset_name=name, timeout=timeout)

    def import_query(self, query: str, *, name: str | None = None, timeout: float = 3600.0, **config: Any) -> Source:
        """Import the result of a custom query into the workspace as a new source.

        Args:
            query: The SQL whose result becomes the source.
            name: Name for the new source.
            timeout: Seconds to wait for the import job.
            **config: Connector config overrides.

        Returns:
            The new [`Source`](#source).
        """
        return self.run_import({"query": query, **config}, dataset_name=name, timeout=timeout)

    def direct_query_table(
        self,
        table: str,
        *,
        ordering_column: str,
        name: str | None = None,
        database: str | None = None,
        schema: str | None = None,
        warehouse: str | None = None,
        append_only: bool = False,
        statement_timeout_seconds: int | None = None,
        max_rows_scanned: int | None = None,
        relation: str | None = None,
        parent_id: str | None = None,
    ) -> Source:
        """Read one table where it lives instead of importing a copy of it.

        The source is created from the remote's catalogue rather than ingested, so this returns
        at once and there is no job to wait on — but every query against it then runs against
        the origin database and is subject to its statement timeout. Import instead when the
        data must be stable and queried repeatedly and cheaply.

        Supported on PostgreSQL, MySQL, Snowflake and ClickHouse; storage connectors are pointed
        at a path, so use [`create_direct_query_source`](#create_direct_query_source) for those.

        Args:
            table: Table to read.
            ordering_column: Column the rows are paged by. Required, and it should be unique and
                non-null: rows are paged straight from the remote, and without a stable sort the
                same row can appear on two pages or none.
            name: Name for the new source. Derived from the table when omitted.
            database: Database the table is in, where it is not the connector's own.
            schema: Schema the table is in (PostgreSQL and Snowflake).
            warehouse: Warehouse to run against (Snowflake).
            append_only: Declare that rows are only ever added, never updated or deleted.
            statement_timeout_seconds: Cap on how long one remote statement may run.
            max_rows_scanned: Cap on how many rows one remote statement may scan.
            relation: Relation to read, where it is not `table`.
            parent_id: Folder to create the source under.

        Returns:
            The new [`Source`](#source), already queryable.

        Raises:
            RootCauseError: The connector cannot be queried directly, or the settings are ones a
                direct query cannot honour. The reason says which.
            TypeError: An argument this does not take. Every setting is named here rather than
                swept into the connector selection, because one that reached the selection would
                be accepted by the API, ignored, and leave a source with no cap and no complaint.
        """
        selection: dict[str, Any] = {"table": table}
        if database is not None:
            selection["database"] = database
        if schema is not None:
            selection["schema"] = schema
        if warehouse is not None:
            selection["warehouse"] = warehouse

        return self.create_direct_query_source(
            selection,
            ordering_column=ordering_column,
            name=name or table,
            append_only=append_only,
            statement_timeout_seconds=statement_timeout_seconds,
            max_rows_scanned=max_rows_scanned,
            relation=relation,
            parent_id=parent_id,
        )

    def create_direct_query_source(
        self,
        config: dict[str, Any],
        *,
        ordering_column: str,
        name: str,
        append_only: bool = False,
        statement_timeout_seconds: int | None = None,
        max_rows_scanned: int | None = None,
        relation: str | None = None,
        parent_id: str | None = None,
    ) -> Source:
        """Create a directly-queried source from a raw, connector-specific selection.

        The escape hatch under [`direct_query_table`](#direct_query_table), and the way to point
        a direct query at a storage connector: `{"path": "lake/readings"}` for S3, Google Cloud
        Storage and Azure Data Lake, which are read in place as Parquet.

        Args:
            config: The connector's own selection payload.
            ordering_column: Column the rows are paged by.
            name: Name for the new source.
            append_only: Declare that rows are only ever added, never updated or deleted. Lets a
                digital twin pin its training window by watermark instead of copying the rows.
            statement_timeout_seconds: Cap on how long one remote statement may run.
            max_rows_scanned: Cap on how many rows one remote statement may scan. SQL connectors
                only — a row cap has no file analogue, so storage connectors refuse it.
            relation: Relation to read, where it is not the config's table or resolved from the
                bucket and path.
            parent_id: Folder to create the source under; omitted files it at the workspace root.

        Returns:
            The new [`Source`](#source). Its `read_mode` is `"direct_query"` even against a
            platform too old to report the field back — this call asked for that mode, so it
            does not have to be told. Columns the remote has that the platform has no type for
            are left out, and listed on [`dropped_columns`](#dropped_columns).
        """
        body: dict[str, Any] = {
            "workspaceId": self._workspace_id,
            "datasetName": name,
            "config": config,
            "orderingColumn": ordering_column,
            "appendOnly": append_only,
        }
        if statement_timeout_seconds is not None:
            body["statementTimeoutSeconds"] = statement_timeout_seconds
        if max_rows_scanned is not None:
            body["maxRowsScanned"] = max_rows_scanned
        if relation is not None:
            body["relation"] = relation
        if parent_id is not None:
            body["parentId"] = parent_id

        envelope = self._transport.request(
            "POST",
            f"/api/v1/connectors/{self.id}/direct-query",
            json_body=body,
        )
        created = envelope.get("data", envelope)
        source_id = expect(envelope, "sourceId", "directly-queried source")
        doc = self._transport.request(
            "GET", f"/api/v1/workspaces/{self._workspace_id}/sources/{source_id}"
        )
        source = Source(self._transport, self._workspace_id, dict(doc.get("data", doc)))
        source.doc["droppedColumns"] = list(created.get("droppedColumns") or []) if isinstance(created, dict) else []

        source.doc.setdefault("readMode", "direct_query")
        source.doc.setdefault("directQuery", {
            "orderingColumn": ordering_column,
            "appendOnly": append_only,
            "statementTimeoutSeconds": statement_timeout_seconds,
            "maxRowsScanned": max_rows_scanned,
        })
        return source

    def run_import(self, config: dict[str, Any], *, dataset_name: str | None = None, timeout: float = 3600.0) -> Source:
        """Import with a raw, connector-specific payload.

        The escape hatch under `import_table` and `import_query`.

        Args:
            config: The connector's own import payload.
            dataset_name: Name for the new source.
            timeout: Seconds to wait for the import job.

        Returns:
            The new [`Source`](#source).
        """
        body: dict[str, Any] = {"workspaceId": self._workspace_id, "config": config}
        if dataset_name:
            body["datasetName"] = dataset_name
        envelope = self._transport.request(
            "POST",
            f"/api/v1/connectors/{self.id}/import",
            json_body=body,
        )
        job_id = expect(envelope, "jobId", "import job")
        job = poll_job(self._transport, self._workspace_id, job_id, label=f"import {self.name}", timeout=timeout)
        dataset_id = job.get("domainEntityId") or job.get("datasetId")
        listing = self._transport.request("GET", f"/api/v1/workspaces/{self._workspace_id}/sources")
        docs = list(listing.get("data", []))
        for doc in docs:
            if dataset_id and (doc.get("id") == dataset_id or doc.get("_id") == dataset_id):
                return Source(self._transport, self._workspace_id, doc)
        if docs:
            newest = max(docs, key=lambda d: str(d.get("createdAt", "")))
            return Source(self._transport, self._workspace_id, newest)
        raise RootCauseError("Import finished but no dataset was found in the workspace")

    def __repr__(self) -> str:
        return f"Connector({self.name!r}, type={self.doc.get('type')})"


class Workspace:
    """A workspace handle: sources, datasets (views), twins, connectors, ontology."""

    def __init__(self, transport: Transport, doc: dict[str, Any]) -> None:
        self._transport = transport
        self.doc = doc
        self.ontology = Ontology(transport, self.id)

    def link(self) -> "PlatformLink":
        """The workspace's home page on the platform, as a clickable URL."""
        from rootcause._links import workspace_link

        return workspace_link(self._transport, self.id)

    @property
    def id(self) -> str:
        return str(self.doc.get("id") or self.doc.get("_id"))

    @property
    def name(self) -> str:
        return str(self.doc.get("name", self.id))

    def _list(self, path: str, params: dict[str, str] | None = None) -> list[dict[str, Any]]:
        query = dict(params or {})
        docs: list[dict[str, Any]] = []
        seen: set[str] = set()
        while True:
            envelope = self._transport.request(
                "GET", f"/api/v1/workspaces/{self.id}{path}", params=query or None,
            )
            docs.extend(envelope.get("data", []))
            page = envelope.get("pagination", {})
            if not page.get("hasMore"):
                return docs
            cursor = page.get("cursor")
            if not cursor or cursor in seen:
                raise MalformedResponseError("The list did not advance its pagination cursor")
            seen.add(cursor)
            query["cursor"] = cursor

    def detect_document_tables(self, source_ids: list[str]) -> DetectedDocumentTables:
        """Find existing tables in uploaded documents without importing them.

        Args:
            source_ids: Document ids in this workspace.

        Returns:
            Table previews, damage warnings and each document's conversion readiness.

        Raises:
            RootCauseError: Any document is inaccessible or detection fails.

        Examples:
            >>> detected = ws.detect_document_tables(["invoice-document"])
        """
        return self._transport.request("POST", f"/api/v1/workspaces/{self.id}/document-extractions/detect-tables", json_body={"sourceIds": source_ids})

    def suggest_document_schema(self, source_ids: list[str]) -> SchemaSuggestion:
        """Suggest fields for one row per document, preserving examples and evidence.

        Args:
            source_ids: Document ids in this workspace.

        Returns:
            Typed columns and corpus evidence; keep the returned examples for extraction.

        Raises:
            RootCauseError: A document is inaccessible, suggestion fails or its bound expires.

        Examples:
            >>> schema = ws.suggest_document_schema(["invoice-document"])
        """
        return self._transport.request("POST", f"/api/v1/workspaces/{self.id}/document-extractions/suggest-schema", json_body={"sourceIds": source_ids})

    def suggest_document_entity_types(self, source_ids: list[str]) -> EntityTypesSuggestion:
        """Suggest repeated entities for one row per mention within documents.

        Args:
            source_ids: Document ids in this workspace.

        Returns:
            Entity types, typed fields and corpus evidence explaining each suggestion.

        Raises:
            RootCauseError: A document is inaccessible, suggestion fails or its bound expires.

        Examples:
            >>> types = ws.suggest_document_entity_types(["contract-document"])
        """
        return self._transport.request("POST", f"/api/v1/workspaces/{self.id}/document-extractions/suggest-entity-types", json_body={"sourceIds": source_ids})

    def preview_document_extraction(self, request: PublicDocumentExtractionRequestBody) -> ExtractionResult:
        """Preview extraction on a bounded sample without creating tables.

        Args:
            request: Document ids, extractionMode (auto_tables, schema or entities),
                and the suggested columns or entityTypes. The workspace id comes
                from this workspace's URL. The server forces preview.

        Returns:
            Sample tables and notes; no persisted dataset is created.

        Raises:
            RootCauseError: Access is refused or the extraction settings are invalid.

        Examples:
            >>> sample = ws.preview_document_extraction({"datasetIds": ["doc"], "extractionMode": "auto_tables"})
        """
        return self._transport.request("POST", f"/api/v1/workspaces/{self.id}/document-extractions/preview", json_body=request)

    def documents_to_dataset(self, request: PublicDocumentExtractionRequestBody) -> ExtractionResult:
        """Start extracting documents into tables using the existing workflow.

        Args:
            request: Document ids, extractionMode (auto_tables, schema or entities),
                columns or entityTypes, optional tableSelection and targetName.
                The workspace id comes from this workspace's URL.

        Returns:
            Accepted runId and target ids. A runId means work started, not that rows are ready.

        Raises:
            RootCauseError: Write access is missing or the extraction settings are invalid.

        Examples:
            >>> run = ws.documents_to_dataset({"datasetIds": ["doc"], "extractionMode": "auto_tables"})
        """
        return self._transport.request("POST", f"/api/v1/workspaces/{self.id}/document-extractions/extract", json_body=request)

    def append_documents_to_extraction(self, target_id: str, document_ids: list[str]) -> AppendResult:
        """Append new documents through the target's saved extraction recipe.

        Args:
            target_id: Existing extraction table or its document set.
            document_ids: Document ids to include; already covered ids are skipped.

        Returns:
            Background run id, appended count and skipped count. A missing runId is a no-op.

        Raises:
            RootCauseError: A target or document is inaccessible, or no saved recipe exists.

        Examples:
            >>> appended = ws.append_documents_to_extraction("fees-table", ["new-contract"])
        """
        return self._transport.request("POST", f"/api/v1/workspaces/{self.id}/document-extractions/append", json_body={"targetId": target_id, "documentIds": document_ids})

    @property
    def sources(self) -> _Collection[Source]:
        collection = _Collection(lambda: self._list("/sources"), lambda doc: Source(self._transport, self.id, doc))
        collection.kind = "source"
        return collection

    @property
    def datasets(self) -> _Collection[Dataset]:
        collection = _Collection(lambda: self._list("/datasets"), lambda doc: Dataset(self._transport, self.id, doc))
        collection.kind = "dataset"
        return collection

    @property
    def twins(self) -> _Collection[Twin]:
        collection = _Collection(lambda: self._list("/digital-twins"), lambda doc: Twin(self._transport, self.id, doc))
        collection.kind = "twin"
        return collection

    @property
    def connectors(self) -> _Collection[Connector]:
        def fetch() -> list[dict[str, Any]]:
            envelope = self._transport.request("GET", "/api/v1/connectors")
            return list(envelope.get("data", []))

        collection = _Collection(fetch, lambda doc: Connector(self._transport, self.id, doc))
        collection.kind = "connector"
        return collection

    def add_connector(self, name: str, type: str) -> Connector:
        """Create a connector whose credentials are entered in the secure form.

        Args:
            name: Name for the connector.
            type: Exact connector type id, for example PostgreSQL or Snowflake.

        Returns:
            The unconfigured connector. Open its credential_flow URL to finish setup.

        Raises:
            RootCauseError: Access is refused or the name or type is invalid.

        Examples:
            >>> connector = ws.add_connector("Warehouse", "PostgreSQL")
            >>> form = connector.credential_flow()
        """
        envelope = self._transport.request(
            "POST", "/api/v1/connectors", json_body={"name": name, "type": type},
        )
        return Connector(self._transport, self.id, envelope["data"])

    def browse_sources(self, *, view: SourceCatalogView = "workspace", parent_id: str | None = None, search: str | None = None, cursor: str | None = None, limit: int = 50) -> SourceCatalogPage:
        """Find sources and connectors visible to you, one catalogue page at a time.

        Args:
            view: Workspace sources or the organisation's shared sources.
            parent_id: Folder or origin to open; omitted lists the root.
            search: Text to match against source names, columns or connector names.
            cursor: Opaque cursor from the previous page, with the same filters.
            limit: Maximum entries per page, from 1 to 1000.

        Returns:
            Typed entries with source columns and folder links or connector status
            and mount state. A cursor is present when another page exists.

        Raises:
            RootCauseError: Access is refused or a filter or cursor is invalid.

        Examples:
            >>> page = ws.browse_sources(view="organisation", search="warehouse")
            >>> names = [entry["name"] for entry in page["entries"]]
        """
        body = {"workspaceId": self.id, "view": view, "limit": limit}
        body.update({key: value for key, value in {"parentId": parent_id, "search": search, "cursor": cursor}.items() if value is not None})
        envelope = self._transport.request("POST", "/api/v1/connectors/catalogue/browse", json_body=body)
        return cast(SourceCatalogPage, envelope["data"])

    def register_connector(self, *, spec_url: str | None = None, catalog: ApiCatalog | None = None, name: str | None = None) -> Connector:
        """Register a REST API without putting its credentials in Python.

        Args:
            spec_url: Specification URL read by the platform's catalogue resolver.
            catalog: Manual typed API catalogue, including baseUrl, auth and endpoints;
                provide exactly one of catalog and spec_url.
            name: Connector name; omitted uses the catalogue title.

        Returns:
            A connector bound to this workspace. Use credential_flow to open its
            secure sign-in form, then test it before using authenticated endpoints.

        Raises:
            RootCauseError: Access is refused or the catalogue cannot be registered.

        Examples:
            >>> connector = ws.register_connector(spec_url="https://api.example.com/openapi.json", name="Metrics")
            >>> flow = connector.credential_flow()
        """
        body: dict[str, Any] = {"workspaceId": self.id}
        body.update({key: value for key, value in {"specUrl": spec_url, "catalog": catalog, "name": name}.items() if value is not None})
        envelope = self._transport.request("POST", "/api/v1/connectors/registrations/register", json_body=body)
        registered = cast(ConnectorRegistered, envelope["data"])
        return Connector(self._transport, self.id, {**registered, "id": registered["connectorId"], "name": registered["name"]})

    def move_source(self, request: PublicMoveCommand) -> MoveCommandResult:
        """Move a workspace link, create or rename a folder, or rename a source.

        Args:
            request: The typed move, createFolder, renameFolder or rename command.
                Folder and link actions name their workspace; source renames name
                the organisation's target. Actor and organisation are server-owned.

        Returns:
            The created or changed link or source identifier.

        Raises:
            RootCauseError: Access is refused, a link is outside the named workspace,
                or the name or destination is invalid.

        Examples:
            >>> moved = ws.move_source({"action": "move", "workspaceId": ws.id,
            ...                         "linkId": "sales-link", "parentId": "reports-folder"})
        """
        envelope = self._transport.request("POST", "/api/v1/sources/commands/move", json_body=request)
        return cast(MoveCommandResult, envelope["data"])

    def unlink_sources(self, source_ids: list[str]) -> UnlinkCommandResult:
        """Remove source links from this workspace while keeping the organisation's tables.

        Args:
            source_ids: Source or folder link identifiers to remove.

        Returns:
            Count and identifiers of removed links.

        Raises:
            RootCauseError: Access is refused or another workspace asset still reads a source.

        Examples:
            >>> removed = ws.unlink_sources(["sales-table"])
        """
        envelope = self._transport.request("POST", "/api/v1/sources/commands/unlink", json_body={"workspaceId": self.id, "sourceIds": source_ids})
        return cast(UnlinkCommandResult, envelope["data"])

    def source_grants(self, source_id: str) -> PublicShareResult:
        """Read all grants before replacing a source's sharing list.

        Args:
            source_id: Source identifier; a document resolves to its origin.

        Returns:
            The sharing target id and complete current user and role grants.

        Raises:
            RootCauseError: The caller lacks full access or the source is absent.

        Examples:
            >>> current = ws.source_grants("sales-table")
            >>> grants = list(current["accessRights"])
        """
        target = quote(source_id, safe="")
        envelope = self._transport.request("GET", f"/api/v1/sources/commands/share/{target}")
        return cast(PublicShareResult, envelope["data"])

    def share_source(self, request: PublicShareCommand) -> PublicShareResult:
        """Set who may use a source in the organisation.

        Args:
            request: Target identifier and complete access-rights list. An empty list unshares it.

        Returns:
            The target identifier and stored grants.

        Raises:
            RootCauseError: The caller lacks full access, or a grant is invalid.

        Examples:
            >>> shared = ws.share_source({"targetId": "sales-table", "accessRights": []})
        """
        envelope = self._transport.request("POST", "/api/v1/sources/commands/share", json_body=request)
        return cast(PublicShareResult, envelope["data"])

    def set_ordering_columns(self, columns: list[OrderingColumnChoice]) -> SetOrderingColumnsResult:
        """Choose stable ordering columns for live connector tables.

        Args:
            columns: Each table identifier and the column name its source declares.

        Returns:
            Choices set and per-table refusals; inspect both lists.

        Raises:
            RootCauseError: The caller cannot write one of the tables or the request is invalid.

        Examples:
            >>> ordered = ws.set_ordering_columns([{"tableId": "sales-table", "column": "order_id"}])
        """
        envelope = self._transport.request("POST", "/api/v1/sources/commands/ordering-columns", json_body={"columns": columns})
        return cast(SetOrderingColumnsResult, envelope["data"])

    def dataset(self, needle: str) -> Dataset:
        return self.datasets[needle]

    def source(self, needle: str) -> Source:
        return self.sources[needle]

    def twin(self, needle: str, version_id: str | None = None) -> Twin:
        """Find the workspace's twin by name or id, at one of its versions when `version_id` names it.

        Without `version_id` the twin reads its current version.
        """
        twin = self.twins[needle]
        return twin.at_version(version_id) if version_id else twin

    def list_twins(self) -> list[Twin]:
        """List every digital twin in this workspace, following public API pages.

        Returns:
            Twin handles in the server's order.

        Raises:
            RootCauseApiError: Access is denied or the public API refuses a page.
            MalformedResponseError: The server repeats a pagination cursor.

        Examples:
            ```python
            for twin in ws.list_twins():
                print(twin.name, twin.kind)
            ```
        """
        return list(self.twins)

    def list_simulations(
        self, *, twin_id: str | None = None, scenario_type: str | None = None,
        status: str | None = None,
    ) -> list[SimulationResult]:
        """Find stored simulations, newest first, following every result page.

        Args:
            twin_id: Restrict the search to this twin.
            scenario_type: Scenario family, for example ``prediction``.
            status: Run status, for example ``completed``.

        Returns:
            Result handles for every matching stored run.

        Raises:
            RootCauseApiError: A filter is invalid or the workspace is inaccessible.
            MalformedResponseError: Pagination does not advance.

        Examples:
            ```python
            for run in ws.list_simulations(twin_id=twin.id, status="completed"):
                print(run.run_id, run.run["status"])
            ```
        """
        params = {key: value for key, value in {
            "digitalTwinId": twin_id, "scenarioType": scenario_type, "status": status,
        }.items() if value is not None}
        return [
            SimulationResult(self._transport, self.id, doc["id"], doc, doc.get("scenario"))
            for doc in self._list("/simulations", params)
        ]

    def scored_rows(self, run_id: str) -> ScoreResult:
        """Open the complete row recommendations of an earlier scoring run.

        Args:
            run_id: The scoring simulation identifier in this workspace.

        Returns:
            A lazy result handle; ``digest`` reads counts and ``to_frame()`` pages rows.

        Raises:
            RootCauseApiError: On reading the handle, the run is absent, unfinished,
                inaccessible or has no scoring results.

        Examples:
            ```python
            scored = ws.scored_rows("run-id")
            print(scored.digest)
            print(scored.to_frame())
            ```
        """
        return ScoreResult(self._transport, self.id, run_id)

    def simulation(self, run_id: str) -> SimulationResult:
        """Open a stored simulation run without starting another run.

        Args:
            run_id: The simulation run identifier in this workspace.

        Returns:
            A result handle with the stored run and scenario.

        Raises:
            RootCauseApiError: The run is absent or inaccessible.

        Examples:
            ```python
            result = ws.simulation("run-id")
            print(result.run["status"])
            print(result.to_frame())
            ```
        """
        envelope = self._transport.request("GET", f"/api/v1/workspaces/{self.id}/simulations/{run_id}")
        doc = envelope.get("data", envelope)
        return SimulationResult(self._transport, self.id, run_id, doc, doc.get("scenario"))

    def query_sql(self, sql: str, table_ids: list[str], *, limit: int = 100, offset: int | None = None) -> TableQueryResponse:
        """Query current table versions with read-only SQL.

        Args:
            sql: One read-only statement naming each table by its quoted id.
            table_ids: Every source or dataset read by the statement.
            limit: Requested row cap, bounded by the server.
            offset: Continuation offset from a previous result.
        Returns:
            Rows, columns, input-version receipts and an optional nextOffset.
        Raises:
            RootCauseApiError: SQL, table access or execution limits refused the query.
        Examples:
            >>> ws.query_sql('SELECT COUNT(*) AS n FROM "orders"', ["orders"])
        """
        body: dict[str, Any] = {"sql": sql, "tableIds": table_ids, "limit": limit}
        if offset is not None:
            body["offset"] = offset
        return cast(TableQueryResponse, self._transport.request("POST", "/api/v1/recipes/query", json_body=body))

    def link_sources(self, source_ids: list[str], *, parent_source_id: str | None = None) -> LinkSourcesResult:
        """Make existing organisation sources available in this workspace.

        Args:
            source_ids: Readable source or folder ids to link; must not be empty.
            parent_source_id: Destination folder, or the workspace root when omitted.
        Returns:
            Counts of new and existing links, and adoptionFailed if ontology adoption failed.
        Raises:
            RootCauseApiError: A source is unreadable or the workspace is not writable.
        Examples:
            >>> ws.link_sources(["source-id"])
        """
        body: dict[str, Any] = {"sourceIds": source_ids}
        if parent_source_id is not None:
            body["parentSourceId"] = parent_source_id
        envelope = self._transport.request("POST", f"/api/v1/workspaces/{self.id}/sources/link", json_body=body)
        return cast(LinkSourcesResult, envelope.get("data", envelope))

    def check_dataset(self, name: str, sources: list[PublicRecipeSource], operations: list[Operation]) -> CreateChecked:
        """Validate a recipe definition without creating or building a dataset.

        Args:
            name: Proposed dataset name.
            sources: Accessible source or recipe inputs.
            operations: Authored steps over the named inputs.
        Returns:
            The checked definition and warnings about reading it live.
        Raises:
            RootCauseApiError: An input is inaccessible or the definition is invalid.
        Examples:
            >>> ws.check_dataset("First orders", [{"id": "orders", "type": "DATASET", "conceptIds": []}], [])
        """
        return cast(CreateChecked, self._transport.request("POST", "/api/v1/recipes/check", json_body={"workspaceId": self.id, "name": name, "sources": sources, "operations": operations}))

    def create_dataset(self, name: str, sources: list[PublicRecipeSource], operations: list[Operation], *, idempotency_key: str | None = None) -> DatasetDocument:
        """Create a dataset through the recipe service's single writer.

        Args:
            name: Name for the dataset.
            sources: Source or recipe inputs. For selected concepts, include the
                conceptVersions returned by a current dataset read.
            operations: Authored steps; sourceId names an input or earlier step.
            idempotency_key: Reuse this key for retries of this creation.
        Returns:
            The saved dataset document, including its public id and name.
        Raises:
            RootCauseApiError: Access or validation refused the creation.
        Examples:
            >>> saved = ws.create_dataset("First orders", [{"id": "orders", "type": "DATASET", "conceptIds": []}], [{"id": "first", "sourceId": "orders", "config": {"type": "LIMIT", "n": 25}}])
        """
        envelope = self._transport.request("POST", f"/api/v1/workspaces/{self.id}/datasets", json_body={"name": name, "sources": sources, "operations": operations}, headers={"Idempotency-Key": idempotency_key or str(uuid4())})
        return cast(DatasetDocument, envelope.get("data", envelope))

    def plan_dataset(
        self,
        outcomes: list[str],
        *,
        anchors: list[str | BuilderAnchor] | None = None,
        exclude: list[str] | None = None,
        aggregations: dict[str, str] | None = None,
    ) -> PlanResponse:
        """Plan a causal dataset (Quick build) from what to explain and what to analyse it across.

        Nothing is run or saved. Outcomes alone list the anchors they allow in
        `anchorOptions` (dates, entities, places), with the reason any is not
        allowed; with anchors the plan previews the dataset's `shape` (grain,
        row estimate, twin type), its `columns` and the Anchor SQL it compiles
        to. Problems that stop it compiling are in `errors`, each with a fix.

        Args:
            outcomes: Measures, categories, yes/no columns or metrics to
                explain, by name, schemaFieldName or concept id.
            anchors: Date, entity or place concepts to group by, as names or
                ids, or `{"conceptId": ..., "grain": "week"}` dicts that also
                set a grain, a filter or `mode="filter"` to scope without
                grouping.
            exclude: Concepts to leave out of the dataset.
            aggregations: An aggregation per concept (sum, avg, min, max,
                last, first, count); the rest take their derived one.

        Returns:
            The plan. Pass it to [`create_dataset_from_plan`](#create_dataset_from_plan)
            to save it.

        Raises:
            RootCauseApiError: An outcome does not resolve or the platform
                refuses the read.

        Examples:
            >>> ws.plan_dataset(["Sales"])["anchorOptions"]
            >>> plan = ws.plan_dataset(["Sales"], anchors=[{"conceptId": "Date", "grain": "week"}, "Store"])
        """
        spec: BuilderSpec = {
            "outcomes": outcomes,
            "anchors": [{"conceptId": anchor} if isinstance(anchor, str) else anchor for anchor in anchors or []],
            "exclude": exclude or [],
            "aggregations": aggregations or {},
        }
        return cast(PlanResponse, self._transport.request("POST", f"/api/v1/workspaces/{self.id}/datasets/plan", json_body={"spec": spec})["data"])

    def create_dataset_from_plan(self, name: str, plan: PlanResponse | BuilderSpec, *, into: str | None = None) -> QuickBuildResponse:
        """Save a planned Quick build as a dataset that carries its spec.

        Args:
            name: Name for the dataset.
            plan: A plan from [`plan_dataset`](#plan_dataset), or its `spec`.
            into: The id of an empty dataset, or one an earlier build made, to
                write into instead of creating one.

        Returns:
            The dataset's `datasetId`, its Anchor SQL, grain, twin type and row
            estimate.

        Raises:
            RootCauseApiError: The plan has a problem (its code and fix are in
                the error), or the save was refused.

        Examples:
            >>> built = ws.create_dataset_from_plan("Sales by store and week", plan)
            >>> ws.dataset(built["datasetId"])
        """
        spec = cast(BuilderSpec, plan.get("spec", plan))
        body = {"name": name, "spec": spec, **({"intoDatasetId": into} if into else {})}
        return cast(QuickBuildResponse, self._transport.request("POST", f"/api/v1/workspaces/{self.id}/datasets/quick-build", json_body=body)["data"])

    def search_datasets(self, query: str = "", *, limit: int = 10) -> list[DatasetSearchItem]:
        """Find datasets by their name or description.

        Args:
            query: Words to match in names and descriptions. Empty lists newest
                datasets first; a nonempty query returns only matches.
            limit: Maximum results, from 1 to 50.

        Returns:
            Visible dataset identifiers and summaries, with columns from their
            completed stored versions when available.

        Raises:
            RootCauseApiError: The platform refuses the read or is unavailable.

        Examples:
            >>> ws.search_datasets("orders")
        """
        return cast(list[DatasetSearchItem], self._transport.request("GET", f"/api/v1/workspaces/{self.id}/datasets/search", params={"query": query, "limit": limit})["data"])

    def recommended_views(self) -> DatasetRecommendations:
        """Find sources that can be joined or stacked.

        Returns:
            Ontology recommendations; this does not create a dataset.

        Raises:
            RootCauseApiError: The platform refuses the read or is unavailable.

        Examples:
            >>> ws.recommended_views()["recommendedViews"]
        """
        return cast(DatasetRecommendations, self._transport.request("GET", f"/api/v1/workspaces/{self.id}/datasets/recommended")["data"])

    def describe_system(self) -> WorkspaceSystem:
        """Describe the published application graph in this workspace.

        Returns:
            Applications, their dependencies and any cycles.

        Raises:
            RootCauseApiError: The platform refuses the read or is unavailable.

        Examples:
            >>> ws.describe_system()["nodes"]
        """
        return cast(WorkspaceSystem, self._transport.request("GET", f"/api/v1/workspaces/{self.id}/system"))

    def search_conversations(self, query: str = "", *, limit: int = 10, exclude_session_id: str | None = None) -> ConversationSearch:
        """Search recent conversation titles and message content.

        Args:
            query: Words to match in the latest 50 conversations.
            limit: Maximum matches, from 1 to 50.
            exclude_session_id: Optional current conversation to omit.

        Returns:
            Matching summaries and the number of conversations inspected.

        Raises:
            RootCauseApiError: The platform refuses the read or is unavailable.

        Examples:
            >>> ws.search_conversations("revenue forecast")
        """
        params = {"query": query, "limit": limit}
        if exclude_session_id is not None:
            params["excludeSessionId"] = exclude_session_id
        return cast(ConversationSearch, self._transport.request("GET", f"/api/v1/workspaces/{self.id}/conversations", params=params))

    def conversation(self, session_id: str) -> ConversationHistory:
        """Read a conversation in this workspace.

        Args:
            session_id: Identifier returned by search_conversations.

        Returns:
            Messages with their text and tool names, without tool inputs.

        Raises:
            RootCauseApiError: The platform refuses the read or is unavailable.

        Examples:
            >>> ws.conversation("session-id")["messages"]
        """
        return cast(ConversationHistory, self._transport.request("GET", f"/api/v1/workspaces/{self.id}/conversations/{session_id}"))

    def search_docs(self, query: str, *, limit: int = 5) -> list[DocumentationMatch]:
        """Search the current RootCause product documentation.

        Args:
            query: Words to search.
            limit: Maximum results, from 1 to 20.

        Returns:
            Matching page identifiers, URLs and snippets.

        Raises:
            RootCauseApiError: Access is refused or the service is unavailable.

        Examples:
            >>> ws.search_docs("causal discovery")
        """
        return cast(list[DocumentationMatch], self._transport.request("GET", f"/api/v1/workspaces/{self.id}/documentation/search", params={"query": query, "limit": limit})["data"])


    def documentation_page(self, page_id: str) -> DocumentationPage:
        """Read a product documentation page.

        Args:
            page_id: Identifier returned by search_docs.

        Returns:
            Markdown up to 12000 characters and an explicit truncated flag.

        Raises:
            RootCauseApiError: Access is refused or the service is unavailable.

        Examples:
            >>> ws.documentation_page("page-id")["markdown"]
        """
        return cast(DocumentationPage, self._transport.request("GET", f"/api/v1/workspaces/{self.id}/documentation/{page_id}"))


    def background_runs(self, *, entity_id: str | None = None, active_only: bool = False, limit: int = 50) -> list[BackgroundJob]:
        """List recent background work in this workspace.

        Args:
            entity_id: Restrict jobs to one source, dataset or twin.
            active_only: Return only pending and running jobs.
            limit: Maximum jobs to return, from 1 to 200.

        Returns:
            Jobs with their status, progress and stored results when available.

        Raises:
            RootCauseApiError: The credential cannot read this workspace's jobs.

        Examples:
            ```python
            for run in ws.background_runs(active_only=True):
                print(run["id"], run["status"])
            ```
        """
        params = {"activeOnly": str(active_only).lower(), "limit": limit}
        if entity_id is not None:
            params["entityId"] = entity_id
        return cast(list[BackgroundJob], self._transport.request("GET", f"/api/v1/workspaces/{self.id}/jobs", params=params)["data"])

    def background_run(self, run_id: str) -> BackgroundJob:
        """Read a background job without waiting.

        Args:
            run_id: Job id returned by the operation that started it.

        Returns:
            Current status, progress, failure and stored result.

        Raises:
            RootCauseApiError: The job is missing or outside this workspace.

        Examples:
            ```python
            print(ws.background_run("run-id")["status"])
            ```
        """
        return cast(BackgroundJob, self._transport.request("GET", f"/api/v1/workspaces/{self.id}/jobs/{run_id}")["data"])

    def wait_for_background_run(self, run_id: str, *, timeout: float = 300.0) -> BackgroundJob:
        """Wait for an existing job to complete, fail or be cancelled.

        Args:
            run_id: Job id to wait for; this never starts work again.
            timeout: Positive finite number of seconds to wait.

        Returns:
            The terminal job, including its stored result or failure.

        Raises:
            ValueError: The timeout is not positive and finite.
            JobTimeoutError: The wait expired; the job keeps running.
            RootCauseApiError: Reading the job was refused.

        Examples:
            ```python
            run = ws.wait_for_background_run("run-id", timeout=600)
            print(run["status"], run.get("result"))
            ```
        """
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout must be positive and finite")
        return cast(BackgroundJob, _poll(self._transport, f"/api/v1/workspaces/{self.id}/jobs/{run_id}", run_id, "Job", label="background run", interval=1.0, timeout=timeout, raise_on_failure=False, registration_grace=0))

    def cancel_background_run(self, run_id: str) -> BackgroundJobCancellation:
        """Request cancellation of a background job.

        Args:
            run_id: Job to stop in this workspace.

        Returns:
            The cancellation acknowledgement and source-query outcome. Use
            `wait_for_background_run` to establish the terminal status.

        Raises:
            RootCauseApiError: Cancellation is forbidden, unsupported, or the
                job already ended. Requires the `jobs:cancel` scope.

        Examples:
            ```python
            ws.cancel_background_run("run-id")
            print(ws.wait_for_background_run("run-id")["status"])
            ```
        """
        return cast(BackgroundJobCancellation, self._transport.request("POST", f"/api/v1/workspaces/{self.id}/jobs/{run_id}/cancel", max_attempts=1)["data"])

    def upload(self, frame: "pd.DataFrame", name: str, *, wait: bool = True, timeout: float = 600.0) -> Source:
        """Upload a DataFrame as a new source (parquet on the wire, full ingest server-side).

        Args:
            frame: The data to upload.
            name: Name for the new source.
            wait: Block until the schema materialises server side.
            timeout: Seconds to wait for ingest, when `wait` is True.

        Returns:
            The new [`Source`](#source).

        Raises:
            InvalidArgumentError: `frame` is not a usable, non-empty DataFrame,
                or `name` is blank.
        """
        content = _guard.to_parquet(_guard.frame(frame))
        if not str(name).strip():
            raise InvalidArgumentError("name= is blank; a source needs a name to be findable again")

        created = self._transport.request(
            "POST", f"/api/v1/workspaces/{self.id}/sources", json_body={"name": name}
        )
        doc = created.get("data", created)
        source = Source(self._transport, self.id, doc)

        self._transport.request(
            "POST",
            f"/api/v1/workspaces/{self.id}/sources/{source.id}/upload",
            content=content,
            headers={"Content-Type": "application/octet-stream", "x-filename": f"{name}.parquet"},
        )

        if wait:
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                schema = source.schema
                if len(schema) > 0:
                    break
                time.sleep(3.0)
            else:
                raise RootCauseError(f'Upload of "{name}" accepted but ingest produced no schema within {timeout:.0f}s')
        return source

    def create_twin(
        self,
        name: str,
        *,
        kind: str = "static",
        dataset_id: str | None = None,
        source_id: str | None = None,
        time_column: str | None = None,
        environment_columns: list[str] | None = None,
        tags: list[str] | None = None,
    ) -> Twin:
        """Create a twin over a dataset, or directly over a raw source.

        Args:
            name: Name for the twin.
            kind: One of `static`, `temporal`, `multi-environment-static`,
                `multi-environment-temporal`.
            dataset_id: Dataset to train on. Pass this or `source_id`.
            source_id: Raw source to train on, skipping the dataset step.
            time_column: Time column, for temporal kinds.
            environment_columns: Columns that identify an environment, for panel
                kinds.
            tags: Tags to file the twin under.

        Returns:
            The new [`Twin`](#twin), untrained.

        Raises:
            InvalidArgumentError: Both, or neither, of `dataset_id` and
                `source_id` were given, or `kind` is not a known twin kind.
        """
        from rootcause.direct import KIND_RULES

        if dataset_id and source_id:
            raise InvalidArgumentError("Pass either dataset_id or source_id, not both")
        if not dataset_id and not source_id:
            raise InvalidArgumentError("A twin needs data: pass dataset_id= or source_id=")
        _guard.choice(kind, "kind", KIND_RULES)
        body: dict[str, Any] = {"name": name, "type": kind}
        if dataset_id:
            body["datasetId"] = dataset_id
        if source_id:
            body["sourceId"] = source_id
        if time_column:
            body["selectedTimeColumnName"] = time_column
        if environment_columns:
            body["environmentColumns"] = environment_columns
        if tags:
            body["tags"] = tags
        envelope = self._transport.request("POST", f"/api/v1/workspaces/{self.id}/digital-twins", json_body=body)
        doc = envelope.get("data", envelope)
        return Twin(self._transport, self.id, doc)

    def __repr__(self) -> str:
        return f"Workspace({self.name!r}, id={self.id})"

    def _repr_html_(self) -> str:
        counts = {
            "sources": len(self.sources),
            "datasets": len(self.datasets),
            "twins": len(self.twins),
        }
        rows = "".join(f"<tr><td>{key}</td><td>{value}</td></tr>" for key, value in counts.items())
        return f"<div><p><b>{self.name}</b></p><table>{rows}</table></div>"
