"""Generated from contracts/src via generate_reading_types.py. Do not edit."""

from __future__ import annotations

from typing import Any, Literal, TypedDict, Union


class _AppendResultRequired(TypedDict):
    pass

class AppendResult(_AppendResultRequired, total=False):
    runId: Union[str, None]
    appendedDocumentCount: int
    skippedCount: int

class _ApplyReadingRequestBodyRequired(TypedDict):
    overrides: ReadingPatch
    expectedRevision: int

class ApplyReadingRequestBody(_ApplyReadingRequestBodyRequired, total=False):
    workspaceId: str

class _ArrowDecodeRequired(TypedDict):
    kind: Literal['arrow']

class ArrowDecode(_ArrowDecodeRequired, total=False):
    pass

class _BooleanRuleRequired(TypedDict):
    true: list[str]
    false: list[str]
    blank: BooleanBlank

class BooleanRule(_BooleanRuleRequired, total=False):
    pass

class _ColumnByLabelRequired(TypedDict):
    by: Literal['label']
    label: str

class ColumnByLabel(_ColumnByLabelRequired, total=False):
    nth: Union[int, None]
    group: Union[str, None]
    at: Union[int, None]

class _ColumnByOrdinalRequired(TypedDict):
    by: Literal['ordinal']
    ordinal: int

class ColumnByOrdinal(_ColumnByOrdinalRequired, total=False):
    pass

class _ColumnLayoutRequired(TypedDict):
    kind: Literal['column']

class ColumnLayout(_ColumnLayoutRequired, total=False):
    pass

class _ColumnMatchRequired(TypedDict):
    ordinal: int

class ColumnMatch(_ColumnMatchRequired, total=False):
    label: Union[str, None]

class _ColumnPatchRequired(TypedDict):
    match: ColumnMatch
    set: ColumnSpecPatch

class ColumnPatch(_ColumnPatchRequired, total=False):
    drop: Union[bool, None]

_ColumnSpecRequired = TypedDict('_ColumnSpecRequired', {'name': 'str', 'generated': 'bool', 'from': 'ReadingColumnSource', 'type': 'ReadingColumnType', 'trim': 'bool', 'nulls': 'NullRule', 'onUnreadable': 'OnUnreadable'})

class ColumnSpec(_ColumnSpecRequired, total=False):
    number: Union[NumberRule, None]
    datetime: Union[DatetimeRule, None]
    boolean: Union[BooleanRule, None]
    sentinels: Union[list[float], None]
    listSeparator: Union[str, None]
    fractional: Union[Fractional, None]
    expr: Union[str, None]
    unit: Union[str, None]

class _ColumnSpecPatchRequired(TypedDict):
    pass

_ColumnSpecPatchOptional = TypedDict('_ColumnSpecPatchOptional', {'name': 'Union[str, None]', 'generated': 'Union[bool, None]', 'from': 'Union[ReadingColumnSource, None]', 'type': 'Union[ReadingColumnType, None]', 'trim': 'Union[bool, None]', 'number': 'Union[NumberRule, None]', 'datetime': 'Union[DatetimeRule, None]', 'boolean': 'Union[BooleanRule, None]', 'nulls': 'Union[NullRule, None]', 'sentinels': 'Union[list[float], None]', 'listSeparator': 'Union[str, None]', 'fractional': 'Union[Fractional, None]', 'onUnreadable': 'Union[OnUnreadable, None]', 'expr': 'Union[str, None]', 'unit': 'Union[str, None]'}, total=False)

class ColumnSpecPatch(_ColumnSpecPatchRequired, _ColumnSpecPatchOptional):
    pass

class _ColumnSuggestionEvidenceRequired(TypedDict):
    documentCount: int
    totalDocuments: int
    occurrenceCount: int
    sourceKind: str
    justification: str

class ColumnSuggestionEvidence(_ColumnSuggestionEvidenceRequired, total=False):
    sampleWordings: list[str]
    valueMin: Union[float, None]
    valueMax: Union[float, None]

class _CreateTablesRequestRequired(TypedDict):
    sourceId: str
    tables: list[TableToCreate]

class CreateTablesRequest(_CreateTablesRequestRequired, total=False):
    workspaceId: str
    documentVersionId: Union[str, None]

class _CreatedTableRequired(TypedDict):
    tableId: str
    name: str
    revision: int
    dataVersionId: str
    status: ReadingStatus
    findingCount: int
    findings: list[Finding]

class CreatedTable(_CreatedTableRequired, total=False):
    pass

class _CreatedTablesRequired(TypedDict):
    tables: list[CreatedTable]

class CreatedTables(_CreatedTablesRequired, total=False):
    pass

class _DatetimeRuleRequired(TypedDict):
    formats: list[str]

class DatetimeRule(_DatetimeRuleRequired, total=False):
    dayFirst: Union[bool, None]
    serial: Union[DatetimeSerial, None]
    combineWith: Union[str, None]

class _DelimitedDecodeRequired(TypedDict):
    kind: Literal['delimited']
    encoding: EncodingId
    onInvalidBytes: InvalidBytes
    compression: Compression
    delimiter: str
    quote: str
    lenientQuotes: bool
    escape: str
    comment: str
    lineEnd: LineEnd

class DelimitedDecode(_DelimitedDecodeRequired, total=False):
    pass

class _DelimitedDecodePatchRequired(TypedDict):
    kind: Literal['delimited']

class DelimitedDecodePatch(_DelimitedDecodePatchRequired, total=False):
    encoding: Union[EncodingId, None]
    onInvalidBytes: Union[InvalidBytes, None]
    compression: Union[Compression, None]
    delimiter: Union[str, None]
    quote: Union[str, None]
    lenientQuotes: Union[bool, None]
    escape: Union[str, None]
    comment: Union[str, None]
    lineEnd: Union[LineEnd, None]

class _DetectTablesRequestRequired(TypedDict):
    sourceId: str

class DetectTablesRequest(_DetectTablesRequestRequired, total=False):
    workspaceId: str
    documentVersionId: Union[str, None]
    patch: Union[ReadingPatch, None]

class _DetectedDocumentTablesRequired(TypedDict):
    tables: list[DocumentDetectedTable]
    documents: list[DocumentReadiness]

class DetectedDocumentTables(_DetectedDocumentTablesRequired, total=False):
    pass

class _DetectedTablesRequired(TypedDict):
    readings: list[ReadingProposal]

class DetectedTables(_DetectedTablesRequired, total=False):
    findings: list[Finding]
    formulaFindings: list[Finding]

class _DocumentDetectedTableRequired(TypedDict):
    id: str
    name: str
    columns: list[str]
    rowCount: int
    sampleRows: list[dict[str, Any]]
    source: str

class DocumentDetectedTable(_DocumentDetectedTableRequired, total=False):
    warnings: list[str]

class _DocumentExtractionColumnRequired(TypedDict):
    name: str

class DocumentExtractionColumn(_DocumentExtractionColumnRequired, total=False):
    description: str
    dtype: DocumentColumnType
    schemaType: Union[SchemaType, None]
    schemaSubType: Union[SchemaSubType, None]
    categories: Union[list[str], None]
    trueSynonyms: Union[list[str], None]
    falseSynonyms: Union[list[str], None]
    unit: Union[str, None]
    examples: list[tuple[str, str]]
    conceptId: Union[str, None]

class _DocumentReadinessRequired(TypedDict):
    sourceId: str
    status: DocumentReadinessStatus

class DocumentReadiness(_DocumentReadinessRequired, total=False):
    name: Union[str, None]
    error: Union[StructuredError, None]

class _DocumentReviewCandidateRequired(TypedDict):
    category: str
    score: float

class DocumentReviewCandidate(_DocumentReviewCandidateRequired, total=False):
    pass

class _DocumentReviewItemRequired(TypedDict):
    column: str
    surfaceForm: str
    documentIds: list[str]
    count: int
    candidates: list[DocumentReviewCandidate]

class DocumentReviewItem(_DocumentReviewItemRequired, total=False):
    pass

class _DocumentSelectionRequestBodyRequired(TypedDict):
    sourceIds: list[str]

class DocumentSelectionRequestBody(_DocumentSelectionRequestBodyRequired, total=False):
    pass

class _DocumentSetDecodeRequired(TypedDict):
    kind: Literal['documentSet']
    alignedKey: str
    members: list[DocumentSetMember]

class DocumentSetDecode(_DocumentSetDecodeRequired, total=False):
    pass

class _DocumentSetMemberRequired(TypedDict):
    documentId: str
    tableIndex: int

class DocumentSetMember(_DocumentSetMemberRequired, total=False):
    digest: Union[str, None]
    units: Union[list[Union[str, None]], None]
    unstacked: Union[list[str], None]

class _DocumentTableRequired(TypedDict):
    tableId: str
    name: str
    reading: Reading

class DocumentTable(_DocumentTableRequired, total=False):
    pass

class _DocumentTableDecodeRequired(TypedDict):
    kind: Literal['documentTable']
    tableIndex: int

class DocumentTableDecode(_DocumentTableDecodeRequired, total=False):
    pass

class _DocumentTableDecodePatchRequired(TypedDict):
    kind: Literal['documentTable']

class DocumentTableDecodePatch(_DocumentTableDecodePatchRequired, total=False):
    tableIndex: Union[int, None]

class _DocumentTablesRequired(TypedDict):
    tables: list[DocumentTable]

class DocumentTables(_DocumentTablesRequired, total=False):
    pass

class _EntityTypeSpecRequired(TypedDict):
    name: str

class EntityTypeSpec(_EntityTypeSpecRequired, total=False):
    description: str
    columns: list[DocumentExtractionColumn]

class _EntityTypeSuggestionEvidenceRequired(TypedDict):
    documentCount: int
    totalDocuments: int
    instanceCount: int
    sourceKind: str
    justification: str

class EntityTypeSuggestionEvidence(_EntityTypeSuggestionEvidenceRequired, total=False):
    sampleWordings: list[str]

class _EntityTypesSuggestionRequired(TypedDict):
    entityTypes: list[EntityTypeSpec]

class EntityTypesSuggestion(_EntityTypesSuggestionRequired, total=False):
    evidence: Union[list[EntityTypeSuggestionEvidence], None]

class _ErrorCandidateRequired(TypedDict):
    kind: str
    id: str
    name: str

class ErrorCandidate(_ErrorCandidateRequired, total=False):
    score: float
    syntax: Union[str, None]

class _ExtractionResultRequired(TypedDict):
    preview: bool

class ExtractionResult(_ExtractionResultRequired, total=False):
    folderId: Union[str, None]
    datasetIds: list[str]
    tables: list[TableSummary]
    notes: list[str]
    runId: Union[str, None]
    review: list[DocumentReviewItem]

class _FieldAttributionRequired(TypedDict):
    path: str
    by: str
    at: str
    surface: OverrideSurface

class FieldAttribution(_FieldAttributionRequired, total=False):
    pass

class _FindingRequired(TypedDict):
    field: str
    kind: FindingKind
    message: str

class Finding(_FindingRequired, total=False):
    column: Union[str, None]
    attention: FindingAttention
    count: Union[int, None]
    samples: Union[list[str], None]
    detail: Union[str, None]
    fix: Union[ReadingPatch, None]
    orphaned: Union[ColumnPatch, None]
    documentVersionId: Union[str, None]

class _HeaderAtRowRequired(TypedDict):
    by: Literal['row']
    row: int

class HeaderAtRow(_HeaderAtRowRequired, total=False):
    pass

class _HeaderByLabelsRequired(TypedDict):
    by: Literal['labels']
    labels: list[str]

class HeaderByLabels(_HeaderByLabelsRequired, total=False):
    pass

class _InUseBlockerRequired(TypedDict):
    id: str
    name: str

class InUseBlocker(_InUseBlockerRequired, total=False):
    pass

class _JsonDecodeRequired(TypedDict):
    kind: Literal['json']
    encoding: EncodingId
    compression: Compression
    orient: JsonOrient
    recordPath: list[str]
    arrays: JsonArrays

class JsonDecode(_JsonDecodeRequired, total=False):
    pass

class _JsonDecodePatchRequired(TypedDict):
    kind: Literal['json']

class JsonDecodePatch(_JsonDecodePatchRequired, total=False):
    encoding: Union[EncodingId, None]
    compression: Union[Compression, None]
    orient: Union[JsonOrient, None]
    recordPath: Union[list[str], None]
    arrays: Union[JsonArrays, None]

class _LaidOverReadingRequired(TypedDict):
    spec: ReadingSpec
    matches: list[ColumnMatch]

class LaidOverReading(_LaidOverReadingRequired, total=False):
    pass

class _MatrixLayoutRequired(TypedDict):
    kind: Literal['matrix']
    labelHeaders: list[str]
    labelOffsets: list[int]
    pivotLabels: list[str]
    broadcastLabels: list[str]

class MatrixLayout(_MatrixLayoutRequired, total=False):
    hierarchy: Union[LabelHierarchy, None]

class _NoHeaderRequired(TypedDict):
    by: Literal['none']

class NoHeader(_NoHeaderRequired, total=False):
    pass

class _NullRuleRequired(TypedDict):
    use: NullBase
    add: list[str]
    remove: list[str]

class NullRule(_NullRuleRequired, total=False):
    pass

class _NumberRuleRequired(TypedDict):
    decimalMark: DecimalMark
    grouping: DigitGrouping
    percent: PercentScale
    suffixes: bool
    accounting: bool
    trailingMinus: bool
    fractions: bool
    bounds: NumberBounds
    ranges: NumberRanges
    unitInValue: bool
    trailingText: TrailingText

class NumberRule(_NumberRuleRequired, total=False):
    bareNumbers: Union[PercentScale, None]
    currency: Union[str, None]
    trailingWords: Union[str, None]

class _ParquetDecodeRequired(TypedDict):
    kind: Literal['parquet']

class ParquetDecode(_ParquetDecodeRequired, total=False):
    pass

class _ParquetDecodePatchRequired(TypedDict):
    kind: Literal['parquet']

class ParquetDecodePatch(_ParquetDecodePatchRequired, total=False):
    pass

class _PreviewProposalRequestRequired(TypedDict):
    sourceId: str
    proposal: ReadingProposal

class PreviewProposalRequest(_PreviewProposalRequestRequired, total=False):
    workspaceId: str
    documentVersionId: Union[str, None]

class _PreviewReadingRequestBodyRequired(TypedDict):
    overrides: ReadingPatch

class PreviewReadingRequestBody(_PreviewReadingRequestBodyRequired, total=False):
    workspaceId: str

class _PublicDocumentAppendRequestBodyRequired(TypedDict):
    targetId: str
    documentIds: list[str]

class PublicDocumentAppendRequestBody(_PublicDocumentAppendRequestBodyRequired, total=False):
    pass

class _PublicDocumentExtractionRequestBodyRequired(TypedDict):
    extractionMode: DocumentExtractionMode
    datasetIds: list[str]

class PublicDocumentExtractionRequestBody(_PublicDocumentExtractionRequestBodyRequired, total=False):
    columns: Union[list[DocumentExtractionColumn], None]
    entityTypes: Union[list[EntityTypeSpec], None]
    tableSelection: Union[list[str], None]
    targetName: Union[str, None]
    preview: bool

class _ReadingRequired(TypedDict):
    _id: str
    organisationId: str
    tableId: str
    revision: int
    detected: ReadingSpec
    detectorVersion: str
    overrides: list[ReadingOverride]
    effective: ReadingSpec
    status: ReadingStatus
    findings: list[Finding]
    updatedAt: str

class Reading(_ReadingRequired, total=False):
    originId: Union[str, None]
    documentId: Union[str, None]

class _ReadingAppliedRequired(TypedDict):
    revision: int
    dataVersionId: str
    status: ReadingStatus
    findings: list[Finding]

class ReadingApplied(_ReadingAppliedRequired, total=False):
    ordinal: int
    jobId: Union[str, None]

class _ReadingCellOutcomeRequired(TypedDict):
    sourceRow: int
    column: str
    raw: str
    outcome: CellOutcomeKind

class ReadingCellOutcome(_ReadingCellOutcomeRequired, total=False):
    sheet: Union[str, None]

class _ReadingExtentRequired(TypedDict):
    cols: int

class ReadingExtent(_ReadingExtentRequired, total=False):
    rows: Union[int, None]

class _ReadingFileRequired(TypedDict):
    documentId: str
    versionId: str
    name: str
    firstOrdinal: int

class ReadingFile(_ReadingFileRequired, total=False):
    arrivedAt: Union[str, None]
    bytes: Union[int, None]

class _ReadingOverrideRequired(TypedDict):
    patch: ReadingPatch
    by: str
    at: str
    surface: OverrideSurface

class ReadingOverride(_ReadingOverrideRequired, total=False):
    note: Union[str, None]

class _ReadingPatchRequired(TypedDict):
    columns: list[ColumnPatch]

class ReadingPatch(_ReadingPatchRequired, total=False):
    decode: Union[DecodePatch, None]
    region: Union[RegionPatch, None]
    layout: Union[Layout, None]

class _ReadingPreviewRequired(TypedDict):
    effective: ReadingSpec
    columns: list[str]
    rows: list[ReadingPreviewRow]
    rowsIn: int
    rowsOut: int
    outcomes: list[ReadingCellOutcome]
    findingsBefore: list[Finding]
    findingsAfter: list[Finding]

class ReadingPreview(_ReadingPreviewRequired, total=False):
    compiledSql: Union[str, None]
    matches: Union[list[ColumnMatch], None]
    changed: list[str]

class _ReadingPreviewRowRequired(TypedDict):
    sourceRow: int
    values: dict[str, Any]

class ReadingPreviewRow(_ReadingPreviewRowRequired, total=False):
    sheet: Union[str, None]

class _ReadingProposalRequired(TypedDict):
    name: str
    spec: ReadingSpec
    findings: list[Finding]
    detectorVersion: str

class ReadingProposal(_ReadingProposalRequired, total=False):
    id: str
    extent: Union[ReadingExtent, None]

class _ReadingRawSampleRequired(TypedDict):
    lines: list[str]
    lastLines: list[str]
    firstBytesHex: str

class ReadingRawSample(_ReadingRawSampleRequired, total=False):
    truncated: bool

class _ReadingSpecRequired(TypedDict):
    decode: Decode
    region: Region
    layout: Layout
    columns: list[ColumnSpec]

class ReadingSpec(_ReadingSpecRequired, total=False):
    pass

class _ReadingViewRequired(TypedDict):
    reading: Reading
    findings: list[Finding]
    raw: ReadingRawSample

class ReadingView(_ReadingViewRequired, total=False):
    state: ReadingPatch
    attribution: list[FieldAttribution]
    files: Union[list[ReadingFile], None]
    matches: Union[list[ColumnMatch], None]
    detectedMatches: Union[list[ColumnMatch], None]
    laidOver: Union[LaidOverReading, None]

class _RedetectReadingRequestBodyRequired(TypedDict):
    documentVersionId: str
    expectedRevision: int

class RedetectReadingRequestBody(_RedetectReadingRequestBodyRequired, total=False):
    workspaceId: str

class _RefusedValueRequired(TypedDict):
    value: str
    row: int

class RefusedValue(_RefusedValueRequired, total=False):
    column: Union[str, None]

class _RegionRequired(TypedDict):
    header: HeaderLocator
    headerRows: int
    skipRows: int
    footerRows: int
    width: RegionWidth
    badRows: BadRows
    duplicateNames: DuplicateNames
    blankRows: BlankRows
    trailingDelimiter: TrailingDelimiter
    dropIndexColumn: bool

class Region(_RegionRequired, total=False):
    range: Union[str, None]
    workbook: Union[WorkbookRegion, None]

class _RegionPatchRequired(TypedDict):
    pass

class RegionPatch(_RegionPatchRequired, total=False):
    header: Union[HeaderLocator, None]
    headerRows: Union[int, None]
    skipRows: Union[int, None]
    footerRows: Union[int, None]
    width: Union[RegionWidth, None]
    badRows: Union[BadRows, None]
    duplicateNames: Union[DuplicateNames, None]
    blankRows: Union[BlankRows, None]
    trailingDelimiter: Union[TrailingDelimiter, None]
    range: Union[str, None]
    dropIndexColumn: Union[bool, None]
    workbook: Union[WorkbookRegionPatch, None]

class _RemoteErrorRequired(TypedDict):
    system: str

class RemoteError(_RemoteErrorRequired, total=False):
    code: Union[str, None]
    message: Union[str, None]
    sqlFragment: Union[str, None]

class _SchemaDiffRequired(TypedDict):
    pass

class SchemaDiff(_SchemaDiffRequired, total=False):
    added: list[str]
    removed: list[str]
    typeChanged: list[SchemaTypeChange]

class _SchemaSuggestionRequired(TypedDict):
    columns: list[DocumentExtractionColumn]

class SchemaSuggestion(_SchemaSuggestionRequired, total=False):
    evidence: Union[list[ColumnSuggestionEvidence], None]

class _SchemaTypeChangeRequired(TypedDict):
    field: str
    fromType: SchemaType
    toType: SchemaType

class SchemaTypeChange(_SchemaTypeChangeRequired, total=False):
    pass

class _StructuredErrorRequired(TypedDict):
    code: str
    message: str

class StructuredError(_StructuredErrorRequired, total=False):
    kind: Union[str, None]
    detail: Union[str, None]
    candidates: list[ErrorCandidate]
    suggestedFix: Union[SuggestedFix, None]
    suggestedQuery: Union[str, None]
    retryAfter: Union[float, None]
    remote: Union[RemoteError, None]
    span: Union[tuple[int, int], None]
    schemaChange: Union[SchemaDiff, None]
    path: Union[list[Union[str, int]], None]
    blockers: Union[list[InUseBlocker], None]
    hidden: Union[int, None]
    refused: Union[RefusedValue, None]
    operation: Union[str, None]
    target: Union[str, None]
    runId: Union[str, None]

class _SuggestedFixRequired(TypedDict):
    tool: str

class SuggestedFix(_SuggestedFixRequired, total=False):
    args: dict[str, Any]

class _TableLayoutRequired(TypedDict):
    kind: Literal['table']

class TableLayout(_TableLayoutRequired, total=False):
    pass

class _TableSummaryRequired(TypedDict):
    name: str
    rowCount: int
    columns: list[str]
    sampleRows: list[dict[str, Any]]

class TableSummary(_TableSummaryRequired, total=False):
    datasetId: Union[str, None]
    source: Union[str, None]

class _TableToCreateRequired(TypedDict):
    name: str
    proposal: ReadingProposal

class TableToCreate(_TableToCreateRequired, total=False):
    overrides: Union[ReadingPatch, None]

class _UnpivotLayoutRequired(TypedDict):
    kind: Literal['unpivot']
    unpivotLabels: list[str]

class UnpivotLayout(_UnpivotLayoutRequired, total=False):
    labelHeader: Union[str, None]

class _WorkbookDecodeRequired(TypedDict):
    kind: Literal['workbook']
    sheets: list[str]
    stacked: bool
    includeHidden: bool

class WorkbookDecode(_WorkbookDecodeRequired, total=False):
    pass

class _WorkbookDecodePatchRequired(TypedDict):
    kind: Literal['workbook']

class WorkbookDecodePatch(_WorkbookDecodePatchRequired, total=False):
    sheets: Union[list[str], None]
    stacked: Union[bool, None]
    includeHidden: Union[bool, None]

class _WorkbookRegionRequired(TypedDict):
    dropFlagged: bool
    nextLabels: list[str]
    requiredLabels: list[str]
    numericLabels: list[str]
    excludeLabels: list[str]

class WorkbookRegion(_WorkbookRegionRequired, total=False):
    rangeHint: Union[str, None]

class _WorkbookRegionPatchRequired(TypedDict):
    pass

class WorkbookRegionPatch(_WorkbookRegionPatchRequired, total=False):
    rangeHint: Union[str, None]
    dropFlagged: Union[bool, None]
    nextLabels: Union[list[str], None]
    requiredLabels: Union[list[str], None]
    numericLabels: Union[list[str], None]
    excludeLabels: Union[list[str], None]

BadRows = Literal['quarantine', 'pad', 'refuse']

BlankRows = Literal['skip']

BooleanBlank = Literal['false', 'null']

CellOutcomeKind = Literal['unreadable', 'refused']

Compression = Literal['none', 'gzip']

DatetimeSerial = Literal['excel1900']

DecimalMark = Literal['.', ',']

Decode = Union[DelimitedDecode, WorkbookDecode, JsonDecode, ParquetDecode, ArrowDecode, DocumentTableDecode, DocumentSetDecode]

DecodePatch = Union[DelimitedDecodePatch, WorkbookDecodePatch, JsonDecodePatch, ParquetDecodePatch, DocumentTableDecodePatch]

DigitGrouping = Union[DecimalMark, Literal[' ', "'", 'none']]

DocumentColumnType = Literal['number', 'category', 'boolean', 'text']

DocumentExtractionMode = Literal['auto_tables', 'schema', 'entities']

DocumentReadinessStatus = Literal['ready', 'pending', 'extracting', 'failed', 'missing']

DuplicateNames = Literal['suffix']

EncodingId = Literal['utf-8', 'utf-8-sig', 'utf-16le', 'utf-16be', 'windows-1252', 'iso-8859-1', 'iso-8859-15', 'shift_jis', 'euc-jp', 'gb18030', 'big5', 'euc-kr', 'windows-1250', 'windows-1251', 'koi8-r', 'macintosh', 'cp437', 'cp950', 'utf-32le', 'utf-32be']

FindingAttention = Literal['problem', 'note']

FindingKind = Union[Literal['guess', 'tie', 'mixedScale', 'fractional', 'overrideOrphaned', 'formula', 'conflict', 'budget', 'unmeasured'], CellOutcomeKind]

Overrun = Literal['truncate', 'refuse']

Fractional = Union[Literal['keepDecimal', 'round'], Overrun]

HeaderLocator = Union[HeaderByLabels, HeaderAtRow, NoHeader]

InvalidBytes = Literal['refuse', 'quarantineRows']

JsonArrays = Literal['json', 'explode']

JsonOrient = Literal['records', 'lines', 'columns', 'index', 'split', 'values']

LabelHierarchy = Literal['indent', 'bold']

Layout = Union[TableLayout, UnpivotLayout, MatrixLayout, ColumnLayout]

LineEnd = Literal['auto', 'lf', 'crlf', 'cr']

NullBase = Literal['default', 'none']

NumberBounds = Literal['null', 'value']

NumberRanges = Literal['null', 'low', 'mid', 'high', 'category']

OnUnreadable = Literal['null', 'keepText']

OverrideSurface = Literal['ui', 'api', 'agent', 'migration']

PercentScale = Literal['ratio', 'points']

ReadingColumnSource = Union[ColumnByLabel, ColumnByOrdinal]

ReadingColumnType = Literal['text', 'category', 'boolean', 'integer', 'decimal', 'datetime', 'date', 'time', 'duration', 'list', 'json']

ReadingStatus = Literal['ok', 'needsLook', 'failed']

RegionWidth = Literal['header', 'widestRow']

SchemaSubType = Literal['Integer', 'Float', 'UnsignedInteger', 'UnsignedFloat', 'String', 'Number', 'Category', 'Boolean', 'DateTime']

SchemaType = Literal['String', 'Number', 'Boolean', 'DateTime', 'Category', 'Array', 'Unknown', 'None']

TrailingDelimiter = Literal['drop']

TrailingText = Literal['refuse', 'ignore']
