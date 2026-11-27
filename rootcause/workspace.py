"""Platform-mode handles: a workspace and the sources, views, and connectors in it."""

import difflib
import time
from collections.abc import Callable, Iterator
from typing import TYPE_CHECKING, Any, Generic, TypeVar, cast

from rootcause import _guard
from rootcause._http import Transport, expect, poll_job
from rootcause.errors import (
    InvalidArgumentError,
    MalformedResponseError,
    NotFoundInWorkspaceError,
    RootCauseError,
)
from rootcause.connector_contracts import (
    ApiCatalog, ConnectorCredentialFlow, ConnectorRegistered,
    ConnectorBrowsePage, ConnectorEstimate, ConnectorHealth, ConnectorMount, ConnectorPreview,
    ConnectorRelation, ConnectorRun, ConnectorSelection, ConnectorUnmounted, MaterialiseMode,
    MountedFileCopy, MoveCommandResult, PublicMoveCommand, OrderingColumnChoice, PublicShareCommand,
    SetOrderingColumnsResult, PublicShareResult, UnlinkCommandResult, WriteMode, SourceCatalogPage, SourceCatalogView,
)
from rootcause.ontology import Ontology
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
        import pandas as pd

        envelope = self._transport.request("GET", f"{self._path()}/schema")
        entries = envelope.get("data", envelope)
        if isinstance(entries, dict):
            entries = entries.get("schemaEntries") or entries.get("schema") or []
        return pd.DataFrame(entries)

    def to_frame(self) -> "pd.DataFrame":
        blob = self._transport.request_bytes("GET", f"{self._path()}/export/parquet")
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

    def __repr__(self) -> str:
        return f"Dataset({self.name!r}, id={self.id})"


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

    def credential_flow(self) -> ConnectorCredentialFlow:
        """Get the connector's existing secure sign-in form.

        Args:
            None.

        Returns:
            A platform-relative URL for the user to open while signed in. This call
            stores nothing and returns no credential value or invented reference.

        Raises:
            RootCauseError: The caller cannot edit this connector.

        Example:
            >>> flow = ws.connectors["Metrics"].credential_flow()
            >>> flow["url"]
            '/organisation-id/connectors/connector-id'
        """
        envelope = self._transport.request("POST", f"/api/v1/connectors/{self.id}/credential-flow")
        return cast(ConnectorCredentialFlow, envelope["data"])

    def test(self) -> ConnectorHealth:
        """Check the saved sign-in without exposing credentials.

        Args:
            None.

        Returns:
            Connection health, including a coded error when sign-in needs attention.

        Raises:
            RootCauseError: Access is refused or the platform cannot perform the check.

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
            >>> state = ws.connectors["Lake"].copy_state("file-table-id")["copy"]["state"]
        """
        from urllib.parse import quote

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

    def _list(self, path: str) -> list[dict[str, Any]]:
        envelope = self._transport.request("GET", f"/api/v1/workspaces/{self.id}{path}")
        return list(envelope.get("data", []))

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

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
            >>> current = ws.source_grants("sales-table")
            >>> grants = list(current["accessRights"])
        """
        from urllib.parse import quote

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

        Example:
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

        Example:
            >>> ordered = ws.set_ordering_columns([{"tableId": "sales-table", "column": "order_id"}])
        """
        envelope = self._transport.request("POST", "/api/v1/sources/commands/ordering-columns", json_body={"columns": columns})
        return cast(SetOrderingColumnsResult, envelope["data"])

    def dataset(self, needle: str) -> Dataset:
        return self.datasets[needle]

    def source(self, needle: str) -> Source:
        return self.sources[needle]

    def twin(self, needle: str) -> Twin:
        return self.twins[needle]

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
