# Generated from contracts/src by scripts/generate_connector_contracts.py. Do not edit.
"""Connector and source command wire types, owned by the platform TypeSpec contracts."""
from __future__ import annotations
from typing import Any, Literal, TypedDict

ConnectorHealthState = Literal['ready', 'needs_reconnect', 'refused', 'unreachable', 'unverified']

class _ConnectorRemoteRefusalRequired(TypedDict):
    system: str
    message: str

class ConnectorRemoteRefusal(_ConnectorRemoteRefusalRequired, total=False):
    code: str | None

class _ConnectorErrorRequired(TypedDict):
    code: str
    kind: str
    message: str

class ConnectorError(_ConnectorErrorRequired, total=False):
    remote: ConnectorRemoteRefusal | None
    retryAfter: int | None

class _ConnectorHealthRequired(TypedDict):
    state: ConnectorHealthState
    checkedAt: str

class ConnectorHealth(_ConnectorHealthRequired, total=False):
    error: ConnectorError | None
    testedUrl: str | None

CatalogueEntryKind = Literal['namespace', 'relation', 'folder', 'file', 'choice']

class _CatalogueEntryRequired(TypedDict):
    name: str
    kind: CatalogueEntryKind

class CatalogueEntry(_CatalogueEntryRequired, total=False):
    id: str | None
    size: int | None
    modified: str | None
    remoteVersion: str | None

class _ConnectorBrowsePageRequired(TypedDict):
    entries: list[CatalogueEntry]

class ConnectorBrowsePage(_ConnectorBrowsePageRequired, total=False):
    cursor: str | None

SchemaType = Literal['String', 'Number', 'Boolean', 'DateTime', 'Category', 'Array', 'Unknown', 'None']

class PhysicalInt(TypedDict):
    kind: Literal['int']
    bits: Literal[8, 16, 32, 64]
    signed: bool

class PhysicalFloat(TypedDict):
    kind: Literal['float']
    bits: Literal[32, 64]

class PhysicalDecimal(TypedDict):
    kind: Literal['decimal']
    precision: int
    scale: int

class PhysicalBoolean(TypedDict):
    kind: Literal['boolean']

class PhysicalUtf8(TypedDict):
    kind: Literal['utf8']

class PhysicalBinary(TypedDict):
    kind: Literal['binary']

class PhysicalDate(TypedDict):
    kind: Literal['date']

PhysicalTimeUnit = Literal['s', 'ms', 'us', 'ns']

class PhysicalTime(TypedDict):
    kind: Literal['time']
    unit: PhysicalTimeUnit

class _PhysicalTimestampRequired(TypedDict):
    kind: Literal['timestamp']
    unit: PhysicalTimeUnit

class PhysicalTimestamp(_PhysicalTimestampRequired, total=False):
    zone: str | None

class PhysicalDuration(TypedDict):
    kind: Literal['duration']
    unit: PhysicalTimeUnit

class PhysicalList(TypedDict):
    kind: Literal['list']
    element: PhysicalType

PhysicalType = PhysicalInt | PhysicalFloat | PhysicalDecimal | PhysicalBoolean | PhysicalUtf8 | PhysicalBinary | PhysicalDate | PhysicalTime | PhysicalTimestamp | PhysicalDuration | PhysicalList

class _ConnectorColumnRequired(TypedDict):
    name: str
    type: SchemaType
    nullable: bool

class ConnectorColumn(_ConnectorColumnRequired, total=False):
    physical: PhysicalType | None

class _DeclaredForeignKeyRequired(TypedDict):
    columns: list[str]
    references: list[str]
    referencedColumns: list[str]

class DeclaredForeignKey(_DeclaredForeignKeyRequired, total=False):
    name: str

class DeclaredKeys(TypedDict, total=False):
    primaryKey: list[str]
    uniqueKeys: list[list[str]]
    foreignKeys: list[DeclaredForeignKey]
    orderingKey: list[str]
    enforced: bool

class RelationMeasure(TypedDict):
    value: int
    exact: bool

class _ConnectorRelationRequired(TypedDict):
    columns: list[ConnectorColumn]
    keys: DeclaredKeys

class ConnectorRelation(_ConnectorRelationRequired, total=False):
    rows: RelationMeasure | None
    bytes: RelationMeasure | None
    fingerprint: str | None
    modified: str | None

ConnectorPreviewCut = Literal['rows', 'bytes']

class _ConnectorPreviewRequired(TypedDict):
    columns: list[ConnectorColumn]
    rows: list[list[str | None]]
    elapsedMs: int

class ConnectorPreview(_ConnectorPreviewRequired, total=False):
    cut: ConnectorPreviewCut | None

class _ConnectorEstimateRequired(TypedDict):
    namespaces: int
    relations: int
    sampleQueries: int
    keyColumnScans: int
    keyScansMayGrow: bool
    partial: bool

class ConnectorEstimate(_ConnectorEstimateRequired, total=False):
    fullTableScans: int
    conceptCount: int | None

class ConnectorMount(TypedDict):
    connectorId: str
    workspaceId: str
    include: list[list[str]]
    exclude: list[list[str]]
    estimate: ConnectorEstimate

class ConnectorUnmounted(TypedDict):
    wasMounted: bool
    stillMounted: bool

ConnectorRunOperation = Literal['materialise', 'sync', 'write', 'folder']

class _ConnectorRunRequired(TypedDict):
    pipelineRunId: str
    operation: ConnectorRunOperation

class ConnectorRun(_ConnectorRunRequired, total=False):
    tableId: str | None

CopyPrompt = Literal['menu', 'band', 'suggested']

class CopyOffer(TypedDict):
    prompt: CopyPrompt
    keepsOriginal: bool

class NoCopy(TypedDict):
    state: Literal['none']

class _CopyInProgressRequired(TypedDict):
    state: Literal['copying']
    done: int

class CopyInProgress(_CopyInProgressRequired, total=False):
    total: int | None

class CopyDone(TypedDict):
    state: Literal['copied']
    at: str

class _ErrorCandidateRequired(TypedDict):
    kind: str
    id: str
    name: str

class ErrorCandidate(_ErrorCandidateRequired, total=False):
    score: float
    syntax: str | None

class _SuggestedFixRequired(TypedDict):
    tool: str

class SuggestedFix(_SuggestedFixRequired, total=False):
    args: dict[str, Any]

class _RemoteErrorRequired(TypedDict):
    system: str

class RemoteError(_RemoteErrorRequired, total=False):
    code: str | None
    message: str | None
    sqlFragment: str | None

class SchemaTypeChange(TypedDict):
    field: str
    fromType: SchemaType
    toType: SchemaType

class SchemaDiff(TypedDict, total=False):
    added: list[str]
    removed: list[str]
    typeChanged: list[SchemaTypeChange]

class InUseBlocker(TypedDict):
    id: str
    name: str

class _RefusedValueRequired(TypedDict):
    value: str
    row: int

class RefusedValue(_RefusedValueRequired, total=False):
    column: str | None

class _StructuredErrorRequired(TypedDict):
    code: str
    message: str

class StructuredError(_StructuredErrorRequired, total=False):
    kind: str | None
    detail: str | None
    candidates: list[ErrorCandidate]
    suggestedFix: SuggestedFix | None
    suggestedQuery: str | None
    retryAfter: float | None
    remote: RemoteError | None
    span: list[Any] | None
    schemaChange: SchemaDiff | None
    path: list[str | int] | None
    blockers: list[InUseBlocker] | None
    hidden: int | None
    refused: RefusedValue | None
    operation: str | None
    target: str | None
    runId: str | None

class CopyFailed(TypedDict):
    state: Literal['failed']
    error: StructuredError

CopyState = NoCopy | CopyInProgress | CopyDone | CopyFailed

class _MountedFileCopyRequired(TypedDict):
    tableId: str
    offer: CopyOffer
    copy: CopyState

class MountedFileCopy(_MountedFileCopyRequired, total=False):
    pipelineRunId: str | None

class _PostgreSQLSelectionRequired(TypedDict):
    type: Literal['PostgreSQL']

class PostgreSQLSelection(_PostgreSQLSelectionRequired, total=False):
    database: str | None
    schema: str | None
    table: str | None
    query: str | None

class _MySQLSelectionRequired(TypedDict):
    type: Literal['MySQL']

class MySQLSelection(_MySQLSelectionRequired, total=False):
    database: str | None
    table: str | None
    query: str | None

class _ClickHouseSelectionRequired(TypedDict):
    type: Literal['ClickHouse']

class ClickHouseSelection(_ClickHouseSelectionRequired, total=False):
    database: str | None
    table: str | None
    query: str | None

class _SnowflakeSelectionRequired(TypedDict):
    type: Literal['Snowflake']

class SnowflakeSelection(_SnowflakeSelectionRequired, total=False):
    database: str | None
    schema: str | None
    table: str | None
    query: str | None
    warehouse: str | None

class _BigQuerySelectionRequired(TypedDict):
    type: Literal['BigQuery']

class BigQuerySelection(_BigQuerySelectionRequired, total=False):
    projectId: str | None
    dataset: str | None
    table: str | None
    query: str | None
    location: str | None

class _MongoDBSelectionRequired(TypedDict):
    type: Literal['MongoDB']
    database: str
    collection: str

class MongoDBSelection(_MongoDBSelectionRequired, total=False):
    filter: Any
    flattenDepth: int | None
    stringifyArrays: bool | None

class _S3SelectionRequired(TypedDict):
    type: Literal['S3']
    path: str

class S3Selection(_S3SelectionRequired, total=False):
    bucket: str | None
    recursive: bool | None

class _GCSSelectionRequired(TypedDict):
    type: Literal['Google Cloud Storage']
    path: str

class GCSSelection(_GCSSelectionRequired, total=False):
    bucket: str | None
    recursive: bool | None

class _AzureDataLakeSelectionRequired(TypedDict):
    type: Literal['Azure Data Lake']
    path: str

class AzureDataLakeSelection(_AzureDataLakeSelectionRequired, total=False):
    container: str | None
    recursive: bool | None

class DriveItemSelection(TypedDict):
    id: str
    name: str
    mimeType: str

class GoogleDriveSelection(TypedDict):
    type: Literal['Google Drive']
    items: list[DriveItemSelection]

class _RestApiSelectionRequired(TypedDict):
    type: Literal['REST API']

class RestApiSelection(_RestApiSelectionRequired, total=False):
    endpointOperationId: str | None
    path: str | None
    pathParams: dict[str, str] | None
    queryParams: dict[str, str] | None
    headerParams: dict[str, str] | None

ConnectorSelection = PostgreSQLSelection | MySQLSelection | ClickHouseSelection | SnowflakeSelection | BigQuerySelection | MongoDBSelection | S3Selection | GCSSelection | AzureDataLakeSelection | GoogleDriveSelection | RestApiSelection

MaterialiseUpdateMode = Literal['replace', 'extend']

MaterialiseMode = Literal['store', 'resume', 'onDemand'] | MaterialiseUpdateMode

WriteMode = Literal['append', 'merge']

class PublicMoveLink(TypedDict):
    action: Literal['move']
    workspaceId: str
    linkId: str
    parentId: str | None

class _PublicCreateFolderRequired(TypedDict):
    action: Literal['createFolder']
    workspaceId: str
    name: str

class PublicCreateFolder(_PublicCreateFolderRequired, total=False):
    parentId: str | None

class PublicRenameFolder(TypedDict):
    action: Literal['renameFolder']
    workspaceId: str
    linkId: str
    name: str

class _PublicRenameSourceRequired(TypedDict):
    action: Literal['rename']
    targetId: str

class PublicRenameSource(_PublicRenameSourceRequired, total=False):
    name: str | None
    description: str | None

PublicMoveCommand = PublicMoveLink | PublicCreateFolder | PublicRenameFolder | PublicRenameSource

LinkNode = Literal['table', 'origin', 'folder']

class _WorkspaceLinkRecordRequired(TypedDict):
    _id: str
    orgId: str
    workspaceId: str
    createdAt: str

class WorkspaceLinkRecord(_WorkspaceLinkRecordRequired, total=False):
    parentId: str | None
    node: LinkNode | None
    tableId: str | None
    originId: str | None
    folderName: str | None
    datasetId: str | None
    ontologyRequestPending: bool | None
    keyInference: int | None
    overrides: dict[str, Any] | None

class MoveCommandResult(TypedDict, total=False):
    link: WorkspaceLinkRecord | None
    id: str | None
    name: str | None

class UnlinkCommandResult(TypedDict):
    unlinked: int
    removedLinkIds: list[str]

class ResourceAccessRight(TypedDict):
    id: str
    type: Literal['user', 'role']
    access: Literal['none', 'read', 'write', 'full']

class PublicShareResult(TypedDict):
    id: str
    accessRights: list[ResourceAccessRight]

class PublicShareCommand(TypedDict):
    targetId: str
    accessRights: list[ResourceAccessRight]

class OrderingColumnChoice(TypedDict):
    tableId: str
    column: str

class OrderingColumnRefusal(TypedDict):
    tableId: str
    reason: str

class SetOrderingColumnsResult(TypedDict):
    set: list[OrderingColumnChoice]
    refused: list[OrderingColumnRefusal]

ApiAuthType = Literal['none', 'basic', 'bearer', 'oauth2', 'api-key']

ApiAuthLocation = Literal['header', 'query']

class ApiAuthInfo(TypedDict, total=False):
    authType: ApiAuthType
    authLocation: ApiAuthLocation | None
    apiKeyName: str | None

ApiHttpMethod = Literal['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS', 'TRACE']

ApiParamLocation = Literal['path'] | ApiAuthLocation

ApiParamType = Literal['string', 'number', 'integer', 'boolean', 'array', 'object']

class _ApiParamRequired(TypedDict):
    name: str
    location: ApiParamLocation

class ApiParam(_ApiParamRequired, total=False):
    schemaType: ApiParamType
    format: str | None
    enumValues: list[str] | None
    minimum: float | None
    maximum: float | None
    required: bool
    description: str | None
    default: str | int | float | bool | None

PaginationStyle = Literal['none', 'page', 'offset', 'cursor', 'link']

Overrun = Literal['truncate', 'refuse']

class PaginationGuess(TypedDict, total=False):
    style: PaginationStyle
    pageParam: str | None
    sizeParam: str | None
    offsetParam: str | None
    cursorParam: str | None
    nextPath: str | None
    donePath: str | None
    pageSize: int | None
    startPage: int | None
    maxPages: int | None
    onMaxPages: Overrun | None

TimeGranularity = Literal['hour', 'day', 'week', 'month', 'none']

class _TimeBindingRequired(TypedDict):
    startParam: str
    endParam: str

class TimeBinding(_TimeBindingRequired, total=False):
    format: str
    endInclusive: bool
    granularity: TimeGranularity
    maxSpan: str
    chunk: str | None

class _EntityBindingRequired(TypedDict):
    param: str

class EntityBinding(_EntityBindingRequired, total=False):
    location: Literal['query', 'path']
    canon: Literal['as-is', 'upper', 'lower']
    listStyle: Literal['csv', 'repeat', 'none']
    perRequest: int
    sampleValues: list[str]

class GeoPoint(TypedDict):
    lat: float
    lon: float

class _PointBindingRequired(TypedDict):
    latParam: str
    lonParam: str

class PointBinding(_PointBindingRequired, total=False):
    precision: int
    samplePoints: list[GeoPoint]

Axis = Literal['time', 'entity', 'point']

class ResponseEcho(TypedDict, total=False):
    timeColumn: str | None
    timeFormat: str | None
    entityColumn: str | None
    latColumn: str | None
    lonColumn: str | None
    inject: list[Axis]

class RequestLimits(TypedDict, total=False):
    requestsPerMinute: int
    maxRequestsPerQuery: int
    maxRowsPerQuery: int

class Freshness(TypedDict, total=False):
    latency: str
    revisableWindow: str
    coverageStart: str | None

class RequestBinding(TypedDict, total=False):
    version: int
    time: TimeBinding | None
    entity: EntityBinding | None
    point: PointBinding | None
    fixedParams: dict[str, str]
    probeParams: dict[str, str]
    response: ResponseEcho
    limits: RequestLimits
    freshness: Freshness

BindingLevel = Literal['strong', 'weak', 'failed']

class _BindingCheckRequired(TypedDict):
    name: str
    passed: bool
    detail: str

class BindingCheck(_BindingCheckRequired, total=False):
    skipped: bool
    requestUrl: str | None

class _BindingVerificationRequired(TypedDict):
    ok: bool
    level: BindingLevel

class BindingVerification(_BindingVerificationRequired, total=False):
    probedAt: str
    checks: list[BindingCheck]
    sampleRows: list[dict[str, Any]]
    corrections: dict[str, Any] | None

class _ApiEndpointRequired(TypedDict):
    operationId: str
    path: str

class ApiEndpoint(_ApiEndpointRequired, total=False):
    method: ApiHttpMethod
    summary: str | None
    tag: str | None
    parameters: list[ApiParam]
    arrayPaths: list[str]
    dataAccessor: str | None
    columnar: bool
    pagination: PaginationGuess
    binding: RequestBinding | None
    bindingVerification: BindingVerification | None

class _ApiCatalogRequired(TypedDict):
    specUrl: str

class ApiCatalog(_ApiCatalogRequired, total=False):
    specVersion: str | None
    title: str | None
    baseUrl: str | None
    auth: ApiAuthInfo
    endpoints: list[ApiEndpoint]

class _SourceCatalogNodeRequired(TypedDict):
    id: str
    name: str
    columns: list[str]
    kind: Literal['source']

class SourceCatalogNode(_SourceCatalogNodeRequired, total=False):
    parentId: str | None
    parentName: str | None
    format: str | None
    linkId: str | None

SqlConnectorType = Literal['PostgreSQL', 'MySQL', 'ClickHouse']

ConnectorType = SqlConnectorType | Literal['MongoDB', 'S3', 'Google Cloud Storage', 'Google Drive', 'SharePoint', 'Snowflake', 'Redshift', 'BigQuery', 'Databricks', 'Azure Synapse', 'Azure Data Lake', 'Salesforce', 'Hubspot', 'NetSuite', 'Kafka', 'REST API']

class ConnectorCatalogNode(TypedDict):
    kind: Literal['connector']
    id: str
    name: str
    type: ConnectorType | None
    status: Literal['connected', 'error', 'unconfigured']
    mounted: bool

SourceCatalogNodeEntry = SourceCatalogNode | ConnectorCatalogNode

class _SourceCatalogPageRequired(TypedDict):
    entries: list[SourceCatalogNodeEntry]

class SourceCatalogPage(_SourceCatalogPageRequired, total=False):
    cursor: str | None

SourceCatalogView = Literal['workspace', 'organisation']

class _ConnectorRegistrationRequestRequired(TypedDict):
    workspaceId: str

class ConnectorRegistrationRequest(_ConnectorRegistrationRequestRequired, total=False):
    name: str | None
    specUrl: str | None
    catalog: ApiCatalog | None

class ConnectorCredentialFlow(TypedDict):
    connectorId: str
    url: str

class ConnectorRegistered(TypedDict):
    connectorId: str
    name: str
    authType: ApiAuthType
    endpoints: list[str]
    credentialFlow: ConnectorCredentialFlow
