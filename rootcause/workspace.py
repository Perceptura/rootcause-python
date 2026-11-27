"""Platform-mode handles: a workspace and the sources, views, and connectors in it."""

import difflib
import math
import time
from collections.abc import Callable, Iterator
from typing import TYPE_CHECKING, Any, Generic, TypeVar, cast

from rootcause import _guard
from rootcause._http import Transport, _poll, expect, poll_job
from rootcause._public_types import ApiCatalog, ApiEndpoint, BackgroundJob, BackgroundJobCancellation, BindingVerification, RequestBinding, ResponseSample, RestApiProbeConfig, DatasetSearchItem, DatasetRecommendations, WorkspaceSystem, ConversationSearch, ConversationHistory, DocumentationMatch, DocumentationPage
from rootcause.errors import (
    InvalidArgumentError,
    MalformedResponseError,
    NotFoundInWorkspaceError,
    RootCauseError,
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

    def test(self) -> dict[str, Any]:
        """Validate that the stored credentials can reach the external system."""
        envelope = self._transport.request("POST", f"/api/v1/connectors/{self.id}/test")
        return envelope.get("data", envelope)

    def api_catalog(self) -> ApiCatalog | None:
        """Read the saved REST endpoint catalog without making an external request.

        Args:
            None. This handle identifies the connector.

        Returns:
            The catalog and its typed endpoint entries, or None when none is
            stored. Authentication scheme metadata may be included; credential
            values are never returned.

        Raises:
            RootCauseApiError: The connector is inaccessible. Requires
                `connectors:read` on this connector.

        Example:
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

        Example:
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

        Example:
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

        Example:
            ```python
            receipt = connector.verify_request_binding(endpoint, binding)
            print(receipt["ok"], receipt["checks"])
            ```
        """
        result = self._transport.request("POST", f"/api/v1/connectors/{self.id}/extensions", json_body={"extension": {"name": "requestBindingVerify", "endpoint": endpoint, "binding": binding}}, max_attempts=1)
        return cast(BindingVerification, result["verification"])

    def browse(self, level: str, **context: str) -> Any:
        """Walk the external system's hierarchy one level at a time.

        Args:
            level: Which level to list, for example `databases` or `tables`.
            **context: The levels already chosen, narrowing the listing.

        Returns:
            The listing for that level.
        """
        envelope = self._transport.request(
            "GET", f"/api/v1/connectors/{self.id}/browse", params={"level": level, **context}
        )
        return envelope.get("data", envelope)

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

    def add_connector(self, name: str, type: str, **credentials: Any) -> Connector:
        """Register a connector to an external system (credentials are stored encrypted).

        Args:
            name: Name for the connector.
            type: Connector type, for example `PostgreSQL` or `Snowflake`.
                One of the platform's connector type ids, matched exactly: the
                value is case-sensitive.
            **credentials: The connector's credentials. Stored encrypted, and
                never returned by the API.

        Returns:
            The registered [`Connector`](#connector).
        """
        envelope = self._transport.request(
            "POST",
            "/api/v1/connectors",
            json_body={"name": name, "type": type, "credentials": {"type": type, **credentials} if credentials else None},
        )
        doc = envelope.get("data", envelope)
        return Connector(self._transport, self.id, doc)

    def dataset(self, needle: str) -> Dataset:
        return self.datasets[needle]

    def source(self, needle: str) -> Source:
        return self.sources[needle]

    def twin(self, needle: str) -> Twin:
        return self.twins[needle]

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

        Example:
            >>> ws.search_datasets("orders")
        """
        return cast(list[DatasetSearchItem], self._transport.request("GET", f"/api/v1/workspaces/{self.id}/datasets/search", params={"query": query, "limit": limit})["data"])

    def recommended_views(self) -> DatasetRecommendations:
        """Find sources that can be joined or stacked.

        Args:
            None.

        Returns:
            Ontology recommendations; this does not create a dataset.

        Raises:
            RootCauseApiError: The platform refuses the read or is unavailable.

        Example:
            >>> ws.recommended_views()["recommendedViews"]
        """
        return cast(DatasetRecommendations, self._transport.request("GET", f"/api/v1/workspaces/{self.id}/datasets/recommended")["data"])

    def describe_system(self) -> WorkspaceSystem:
        """Describe the published application graph in this workspace.

        Args:
            None.

        Returns:
            Applications, their dependencies and any cycles.

        Raises:
            RootCauseApiError: The platform refuses the read or is unavailable.

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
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

        Example:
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
