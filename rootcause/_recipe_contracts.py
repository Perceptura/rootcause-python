# Generated from contracts/src through TypeSpec OpenAPI. Do not edit.
from typing import Any, Literal, Union
from typing_extensions import NotRequired, TypedDict

Across = Literal['sum', 'avg']

ActorKind = Literal['user', 'agent']

AddStepRequest = TypedDict('AddStepRequest', {
    'recipeId': str,
    'step': Any,
    'position': NotRequired[Union[int, None]],
})

AddStepRequestBody = TypedDict('AddStepRequestBody', {
    'step': Any,
    'position': NotRequired[Union[int, None]],
})

AggregateForecastMode = Union['Across', 'Extremum']

AggregateOperation = TypedDict('AggregateOperation', {
    'type': NotRequired[Literal['AGGREGATE']],
    'groupByColumns': list[str],
    'aggregations': list['AggregationFunction'],
})

AggregationFunction = TypedDict('AggregationFunction', {
    'column': str,
    'function': 'AggregationFunctionType',
    'alias': NotRequired[Union[str, None]],
    'filter': NotRequired[Union['FilterGroupFiltersItem', None]],
    'orderBy': NotRequired[Union[str, None]],
})

AggregationFunctionType = Union['AggregateForecastMode', 'KeepType', 'MedianOrCount', Literal['countDistinct', 'categoryShare']]

AnchorOption = TypedDict('AnchorOption', {
    'conceptId': str,
    'name': str,
    'kind': 'AnchorOptionKind',
    'source': NotRequired[Union[str, None]],
    'values': NotRequired[Union[int, None]],
    'via': NotRequired[Union[str, None]],
    'grains': NotRequired[Union[list['BuilderTimeGrain'], None]],
    'unavailableGrains': NotRequired[list['UnavailableGrain']],
    'levels': NotRequired[Union[list['BuilderPlaceLevel'], None]],
    'span': NotRequired[Union['PlanSpan', None]],
    'selected': NotRequired[bool],
    'unavailable': NotRequired[Union['AnchorUnavailable', None]],
    'places': NotRequired[Union['AnchorPlaces', None]],
})

AnchorOptionKind = Literal['time', 'entity', 'location']

AnchorPlaceLevel = TypedDict('AnchorPlaceLevel', {
    'level': 'BuilderPlaceLevel',
    'values': NotRequired[list['PlaceValue']],
})

AnchorPlaces = TypedDict('AnchorPlaces', {
    'concept': str,
    'levels': NotRequired[list['AnchorPlaceLevel']],
})

AnchorUnavailable = TypedDict('AnchorUnavailable', {
    'code': 'AnchorUnavailableCode',
    'reason': str,
})

AnchorUnavailableCode = Literal['no_join_path', 'outcome_not_resolvable', 'metric_anchor']

ArrayAggregateOperation = TypedDict('ArrayAggregateOperation', {
    'type': NotRequired[Literal['ARRAY_AGGREGATE']],
    'column': str,
    'aggregation': 'ArrayAggregationKind',
    'outputColumn': NotRequired[Union[str, None]],
})

ArrayAggregationKind = Union['MetricRollup', 'MedianOrCount']

ArrayConsolidateGroup = TypedDict('ArrayConsolidateGroup', {
    'columns': list[str],
    'outputColumn': str,
    'dropSource': NotRequired[bool],
    'includeNulls': NotRequired[bool],
})

ArrayConsolidateOperation = TypedDict('ArrayConsolidateOperation', {
    'type': NotRequired[Literal['ARRAY_CONSOLIDATE']],
    'groups': list['ArrayConsolidateGroup'],
})

ArrayDecomposeMode = Literal['position', 'one_hot']

ArrayDecomposeOperation = TypedDict('ArrayDecomposeOperation', {
    'type': NotRequired[Literal['ARRAY_DECOMPOSE']],
    'column': str,
    'mode': NotRequired['ArrayDecomposeMode'],
    'fixedWidth': NotRequired[Union[int, None]],
    'maxColumns': NotRequired[int],
    'outputPrefix': NotRequired[str],
})

ArrayExplodeOperation = TypedDict('ArrayExplodeOperation', {
    'type': NotRequired[Literal['ARRAY_EXPLODE']],
    'column': str,
    'outputColumn': NotRequired[Union[str, None]],
    'preserveIndex': NotRequired[bool],
})

ArrayOperator = Literal['Array contains', 'Array contains any', 'Array contains all', 'Array does not contain', 'Array does not contain any', 'Array does not contain all', 'Array size equal to', 'Array size greater than', 'Array size less than', 'Is Empty', 'Is not Empty']

AsOfDirection = Literal['backward', 'forward', 'nearest']

AsOfStrategy = TypedDict('AsOfStrategy', {
    'type': NotRequired[Literal['asOf']],
    'direction': 'AsOfDirection',
    'tolerance': NotRequired[Union['Tolerance', None]],
})

AuthoredStepOrigin = Union['ActorKind', Literal['quickbuild', 'sql', 'mcp', 'api']]

BadRows = Literal['quarantine', 'pad', 'refuse']

BlankRows = Literal['skip']

BooleanBlank = Literal['false', 'null']

BooleanOperator = Literal['Equal to', 'Not Equal to', 'Is Empty', 'Is not Empty']

BooleanRule = TypedDict('BooleanRule', {
    'true': list[str],
    'false': list[str],
    'blank': 'BooleanBlank',
})

BuildJob = TypedDict('BuildJob', {
    'jobId': str,
    'version': Literal['building'],
})

BuildRequest = TypedDict('BuildRequest', {
    'recipeId': str,
    'force': NotRequired[Union[bool, None]],
    'onStale': NotRequired[Union['OnStale', None]],
    'webhookUrl': NotRequired[Union[str, None]],
})

BuildRequestBody = TypedDict('BuildRequestBody', {
    'force': NotRequired[Union[bool, None]],
    'onStale': NotRequired[Union['OnStale', None]],
    'webhookUrl': NotRequired[Union[str, None]],
})

BuildResponse = Union['BuiltTableState', 'BuildJob']

BuilderAnchor = TypedDict('BuilderAnchor', {
    'conceptId': str,
    'mode': NotRequired['BuilderAnchorMode'],
    'grain': NotRequired[Union['BuilderGrain', None]],
    'role': NotRequired[Union['BuilderAnchorRole', None]],
    'filter': NotRequired[Union['BuilderAnchorFilter', None]],
})

BuilderAnchorFilter = Union['BuilderTimeFilter', 'BuilderRegionFilter', 'BuilderRadiusFilter', 'BuilderValuesFilter']

BuilderAnchorMode = Literal['group', 'filter']

BuilderAnchorRole = Literal['rows', 'environment']

BuilderGrain = Union['BuilderTimeGrain', 'BuilderPlaceLevel']

BuilderPlaceLevel = Literal['city', 'county', 'region', 'country', 'continent']

BuilderRadiusFilter = TypedDict('BuilderRadiusFilter', {
    'kind': Literal['radius'],
    'place': NotRequired[Union[str, None]],
    'lat': NotRequired[Union[float, None]],
    'lon': NotRequired[Union[float, None]],
    'km': float,
})

BuilderRegionFilter = TypedDict('BuilderRegionFilter', {
    'kind': Literal['region'],
    'level': 'BuilderPlaceLevel',
    'values': list[str],
})

BuilderSpec = TypedDict('BuilderSpec', {
    'version': NotRequired[int],
    'outcomes': NotRequired[list[str]],
    'anchors': NotRequired[list['BuilderAnchor']],
    'exclude': NotRequired[list[str]],
    'aggregations': NotRequired[dict[str, Any]],
})

BuilderTimeFilter = TypedDict('BuilderTimeFilter', {
    'kind': Literal['time'],
    'from': NotRequired[Union[str, None]],
    'to': NotRequired[Union[str, None]],
})

BuilderTimeGrain = Literal['day', 'week', 'month', 'quarter', 'year']

BuilderValuesFilter = TypedDict('BuilderValuesFilter', {
    'kind': Literal['values'],
    'values': list[str],
})

BuiltState = TypedDict('BuiltState', {
    'trigger': 'VersionTrigger',
    'triggeredBy': NotRequired[Union['Principal', None]],
    'sourceColumns': NotRequired[Union[dict[str, Any], None]],
    'ontologyVersion': NotRequired[Union[int, None]],
    'conceptIds': NotRequired[list[str]],
    'chain': NotRequired[Union['RecipeChain', None]],
    'grain': NotRequired[Union['Grain', None]],
    'mapEdges': NotRequired[Union[list['MapEdges'], None]],
    'profile': NotRequired[Union['VersionProfile', None]],
    'twinProfile': NotRequired[Union['TwinProfile', None]],
    'digests': NotRequired[Union['VersionDigests', None]],
    'digestInputs': NotRequired[Union['DigestInputs', None]],
    'listSizeSources': NotRequired[Union[dict[str, Any], None]],
    'fingerprint': str,
    'prepared': NotRequired[Union['PreparedOutput', None]],
    'staleNotice': NotRequired[Union['StaleNotice', None]],
    'reproductionMismatch': NotRequired[Union['ReproductionMismatch', None]],
    'sourcesRemoved': NotRequired[Union[list[str], None]],
    'cancelRequestedBy': NotRequired[Union['Principal', None]],
    'backfilled': NotRequired[Union[bool, None]],
    'notify': NotRequired[Union['VersionNotify', None]],
    'operationsHash': NotRequired[Union[str, None]],
    'definition': NotRequired[Union[dict[str, Any], None]],
    'warnings': NotRequired[Union[list['VersionWarning'], None]],
})

BuiltTableState = TypedDict('BuiltTableState', {
    'noChange': NotRequired[Union[bool, None]],
    'forced': NotRequired[Union[bool, None]],
    '_id': str,
    'datasetId': str,
    'tableId': NotRequired[Union[str, None]],
    'schemaVersion': NotRequired[Union[str, None]],
    'organisationId': str,
    'ordinal': int,
    'createdAt': str,
    'createdBy': NotRequired[Union[str, None]],
    'label': NotRequired[Union[str, None]],
    'note': NotRequired[Union[str, None]],
    'event': NotRequired[Union['StateEvent', None]],
    'origin': NotRequired[Union['LegacyStateOrigin', None]],
    'supersedes': NotRequired[Union[str, None]],
    'isTag': NotRequired[Union[bool, None]],
    'autoTagged': NotRequired[Union[bool, None]],
    'storage': NotRequired[Union['StateFileKeys', None]],
    'contentHash': NotRequired[Union[str, None]],
    'sizeBytes': NotRequired[Union[int, None]],
    'pageCount': NotRequired[Union[int, None]],
    'extractionStatus': NotRequired[Union['ExtractionStatus', None]],
    'extractionError': NotRequired[Union['StructuredError', None]],
    'deltaVersion': NotRequired[Union[int, None]],
    'storagePath': NotRequired[Union[str, None]],
    'tree': NotRequired[Union['StateTree', None]],
    'manifest': NotRequired[Union['StateManifest', None]],
    'watermark': NotRequired[Union['Watermark', None]],
    'keyRange': NotRequired[Union['KeyRange', None]],
    'nextRowIndex': NotRequired[Union[int, None]],
    'fingerprint': NotRequired[Union[str, None]],
    'facts': NotRequired[Union['StateFacts', None]],
    'ready': NotRequired[Union['StateReadiness', None]],
    'columns': NotRequired[Union[list['TableColumn'], None]],
    'rowCount': NotRequired[Union[int, None]],
    'bytes': NotRequired[Union[int, None]],
    'importWarnings': NotRequired[Union[list[str], None]],
    'originVersion': NotRequired[Union['OriginVersion', None]],
    'kept': NotRequired[Union[bool, None]],
    'resolvedInputs': NotRequired[Union[list['ResolvedInput'], None]],
    'recipeSnapshot': NotRequired[Union[dict[str, Any], None]],
    'libraryReceipts': NotRequired[list[dict[str, Any]]],
    'inputs': NotRequired[Union[list['Receipt'], None]],
    'made': NotRequired[Union['StateMade', None]],
    'state': NotRequired[Union['VersionState', None]],
    'built': NotRequired[Union['BuiltState', None]],
    'meaning': NotRequired[Union[dict[str, Any], None]],
    'workspaceGrain': NotRequired[Union[dict[str, Any], None]],
})

ByteSize = TypedDict('ByteSize', {
    'bytes': int,
})

CadenceFact = TypedDict('CadenceFact', {
    'unit': str,
    'label': NotRequired[Union[str, None]],
    'stepSeconds': float,
    'regular': bool,
    'multipleShare': float,
    'modalShare': float,
    'entities': int,
    'steps': NotRequired[list['CadenceStep']],
})

CadenceStep = TypedDict('CadenceStep', {
    'stepSeconds': float,
    'count': int,
})

CanonicalFinding = TypedDict('CanonicalFinding', {
    'column': str,
    'status': 'CanonicalStatus',
    'count': int,
    'samples': list[str],
    'message': str,
})

CanonicalRead = TypedDict('CanonicalRead', {
    'valueMap': NotRequired[Union[dict[str, Any], None]],
    'placeType': NotRequired[Union['LocationType', None]],
    'vocabulary': NotRequired[Union[str, None]],
    'gazetteer': NotRequired[Union['GazetteerRead', None]],
    'knownValues': NotRequired[Union[list[str], None]],
    'closed': NotRequired[Union[bool, None]],
    'text': NotRequired[Union[bool, None]],
})

CanonicalStatus = Literal['resolved', 'ambiguous', 'unknown', 'unread']

CellChange = TypedDict('CellChange', {
    'rowIndex': int,
    'column': str,
    'step': NotRequired[Union['StepRef', None]],
    'note': 'CellChangeNote',
    'from': NotRequired[Any],
    'to': NotRequired[Any],
    'keys': NotRequired[Union[dict[str, Any], None]],
})

CellChangeNote = Literal['filled', 'clamped', 'mapped', 'nonFiniteToNull', 'snapped', 'unparsable', 'created', 'aggregated']

CellOutcomeKind = Literal['unreadable', 'refused']

ClipColumnBound = TypedDict('ClipColumnBound', {
    'column': str,
    'lowerQuantile': NotRequired[Union[float, None]],
    'upperQuantile': NotRequired[Union[float, None]],
    'lower': NotRequired[Union[float, None]],
    'upper': NotRequired[Union[float, None]],
    'boundSource': NotRequired[Union[str, None]],
    'unit': NotRequired[Union[str, None]],
})

ClipOutliersOperation = TypedDict('ClipOutliersOperation', {
    'type': NotRequired[Literal['CLIP_OUTLIERS']],
    'column': NotRequired[str],
    'lowerQuantile': NotRequired[float],
    'upperQuantile': NotRequired[float],
    'boundSource': NotRequired[Union[str, None]],
    'columns': NotRequired[Union[list['ClipColumnBound'], None]],
    'lower': NotRequired[Union[float, None]],
    'mode': NotRequired[Union[Literal['quantile', 'bounds'], None]],
    'upper': NotRequired[Union[float, None]],
})

ColumnBounds = TypedDict('ColumnBounds', {
    'min': NotRequired[Union[float, None]],
    'max': NotRequired[Union[float, None]],
})

ColumnByLabel = TypedDict('ColumnByLabel', {
    'by': Literal['label'],
    'label': str,
    'nth': NotRequired[Union[int, None]],
    'group': NotRequired[Union[str, None]],
    'at': NotRequired[Union[int, None]],
})

ColumnByOrdinal = TypedDict('ColumnByOrdinal', {
    'by': Literal['ordinal'],
    'ordinal': int,
})

ColumnDefinition = TypedDict('ColumnDefinition', {
    'column': str,
    'conceptId': NotRequired[Union[str, None]],
    'role': 'ColumnRole',
    'kind': str,
    'nullFraction': NotRequired[Union[float, None]],
    'unit': NotRequired[Union[str, None]],
    'bounds': NotRequired[Union['ColumnBounds', None]],
    'monotone': NotRequired[Union['MonotoneDirection', None]],
    'cumulative': NotRequired[Union[bool, None]],
    'fill': NotRequired[Union['NanFillStrategy', None]],
    'fillValue': NotRequired[Any],
    'seasonal': NotRequired[Union[bool, None]],
    'categories': NotRequired[Union[list[str], None]],
    'valueMap': NotRequired[Union[dict[str, Any], None]],
    'canonical': NotRequired[Union['CanonicalRead', None]],
    'subtype': NotRequired[Union['SchemaSubType', None]],
    'valueClass': NotRequired[Union['ValueClass', None]],
    'cyclic': NotRequired[Union[bool, None]],
    'rung': NotRequired[dict[str, Any]],
    'state': NotRequired[Union['ColumnState', None]],
    'measureKind': NotRequired[Union['MeasureKind', None]],
    'nullCount': NotRequired[Union[int, None]],
    'distinct': NotRequired[Union['DistinctFact', None]],
    'key': NotRequired[Union[bool, None]],
    'observed': NotRequired[Union['ObservedRange', None]],
    'wholeValued': NotRequired[Union[bool, None]],
    'neverNegative': NotRequired[Union[bool, None]],
    'constant': NotRequired[Union[bool, None]],
    'empty': NotRequired[Union[bool, None]],
    'tooSparse': NotRequired[Union[bool, None]],
    'cadence': NotRequired[Union['CadenceFact', None]],
    'seasonalPeriods': NotRequired[Union[list['SeasonalPeriod'], None]],
    'originalFormat': NotRequired[Union[str, None]],
    'isIndex': NotRequired[Union[bool, None]],
    'datetimeBasis': NotRequired[Union['DatetimeBasis', None]],
    'identity': NotRequired[Union['ColumnIdentity', None]],
    'rules': NotRequired[Union[list['RelationshipRule'], None]],
    'prerequisites': NotRequired[Union[list[str], None]],
    'how': NotRequired[dict[str, Any]],
    'conflicts': NotRequired[list['FactConflict']],
})

ColumnFacts = TypedDict('ColumnFacts', {
    'conditionals': NotRequired[Union['ConditionalsFact', None]],
    'nulls': NotRequired[Union[int, None]],
    'distinct': NotRequired[Union['DistinctFact', None]],
    'key': NotRequired[Union['KeyFact', None]],
    'range': NotRequired[Union['RangeFact', None]],
    'levels': NotRequired[Union['LevelsFact', None]],
    'fewValues': NotRequired[Union[list['ValueCount'], None]],
    'constant': NotRequired[Union[bool, None]],
    'empty': NotRequired[Union[bool, None]],
    'tooSparse': NotRequired[Union[bool, None]],
    'wholeValued': NotRequired[Union[bool, None]],
    'neverNegative': NotRequired[Union[bool, None]],
    'type': NotRequired[Union['TypeFact', None]],
    'monotone': NotRequired[Union['MonotoneFact', None]],
    'cadence': NotRequired[Union['CadenceFact', None]],
    'seasonalPeriods': NotRequired[Union['SeasonalFact', None]],
    'measureKind': NotRequired[Union['MeasureKindFact', None]],
    'distribution': NotRequired[Union[list['FactBin'], None]],
    'quantiles': NotRequired[Union[dict[str, Any], None]],
    'topValues': NotRequired[Union[list['ValueCount'], None]],
    'mean': NotRequired[Union[float, None]],
    'spread': NotRequired[Union[float, None]],
    'textKinds': NotRequired[Union[dict[str, Any], None]],
    'valueClass': NotRequired[Union['ValueClass', None]],
    'changeRate': NotRequired[Union[float, None]],
    'placeType': NotRequired[Union['LocationType', None]],
    'sentinel': NotRequired[Union['SentinelFact', None]],
    'zeros': NotRequired[Union['ZerosFact', None]],
    'placeShapes': NotRequired[Union['PlaceShapesFact', None]],
    'lengths': NotRequired[Union['LengthsFact', None]],
    'interval': NotRequired[Union['IntervalFact', None]],
    'trend': NotRequired[Union['TrendFact', None]],
    'gaps': NotRequired[Union['GapFact', None]],
    'recordingCalendar': NotRequired[Union[list['CyclicPattern'], None]],
    'dutyCycles': NotRequired[Union[list['CyclicPattern'], None]],
    'seasonalWindows': NotRequired[Union[list['CyclicPattern'], None]],
    'entityProfiles': NotRequired[Union['EntityProfilesFact', None]],
    'keySketch': NotRequired[Union['KeySketchFact', None]],
    'elementType': NotRequired[Union['SchemaType', None]],
    'elementOccurences': NotRequired[Union[dict[str, Any], None]],
    'sizeDistribution': NotRequired[Union['SizeDistributionFact', None]],
    'jsonObjectFraction': NotRequired[Union[float, None]],
    'unparsedFormat': NotRequired[Union[str, None]],
    'elementRange': NotRequired[Union['RangeFact', None]],
    'elementMean': NotRequired[Union[float, None]],
    'how': NotRequired[dict[str, Any]],
})

ColumnIdentity = TypedDict('ColumnIdentity', {
    'operator': 'IdentityOperator',
    'operands': list[str],
})

ColumnLayout = TypedDict('ColumnLayout', {
    'kind': Literal['column'],
})

ColumnMatch = TypedDict('ColumnMatch', {
    'ordinal': int,
    'label': NotRequired[Union[str, None]],
})

ColumnMeasure = TypedDict('ColumnMeasure', {
    'column': str,
    'state': NotRequired[Union['ColumnState', None]],
})

ColumnPatch = TypedDict('ColumnPatch', {
    'match': 'ColumnMatch',
    'set': 'ColumnSpecPatch',
    'drop': NotRequired[Union[bool, None]],
})

ColumnRole = Literal['time', 'entity', 'feature', 'target', 'working']

ColumnSource = TypedDict('ColumnSource', {
    'source': str,
    'column': str,
    'state': NotRequired[Union['ColumnState', None]],
    'rowsChanged': NotRequired[Union[bool, None]],
})

ColumnSpecPatch = TypedDict('ColumnSpecPatch', {
    'name': NotRequired[Union[str, None]],
    'generated': NotRequired[Union[bool, None]],
    'from': NotRequired[Union['ReadingColumnSource', None]],
    'type': NotRequired[Union['ReadingColumnType', None]],
    'trim': NotRequired[Union[bool, None]],
    'number': NotRequired[Union['NumberRule', None]],
    'datetime': NotRequired[Union['DatetimeRule', None]],
    'boolean': NotRequired[Union['BooleanRule', None]],
    'nulls': NotRequired[Union['NullRule', None]],
    'sentinels': NotRequired[Union[list[float], None]],
    'listSeparator': NotRequired[Union[str, None]],
    'fractional': NotRequired[Union['Fractional', None]],
    'onUnreadable': NotRequired[Union['OnUnreadable', None]],
    'expr': NotRequired[Union[str, None]],
    'unit': NotRequired[Union[str, None]],
})

ColumnState = Literal['same', 'rows', 'values', 'new']

ComparisonOperator = Union['StringOperator', 'NumberOperator', 'BooleanOperator', 'DateOperator', 'ArrayOperator', 'MembershipOperator']

Compression = Literal['none', 'gzip']

ComputeOperation = TypedDict('ComputeOperation', {
    'type': NotRequired[Literal['COMPUTE']],
    'columns': list['ComputedColumn'],
})

ComputedColumn = TypedDict('ComputedColumn', {
    'name': str,
    'expression': str,
})

ConcatenateOperation = TypedDict('ConcatenateOperation', {
    'type': NotRequired[Literal['CONCATENATE']],
    'topSource': NotRequired[Union[str, None]],
    'bottomSource': NotRequired[Union[str, None]],
    'sources': NotRequired[Union[list[str], None]],
    'columnMapping': dict[str, Any],
    'unmatchedRule': 'UnmatchedRuleType',
    'discriminatorColumn': NotRequired[Union[str, None]],
    'discriminatorValues': NotRequired[Union[dict[str, Any], None]],
    'byPosition': NotRequired[Union[bool, None]],
    'keepColumnOrder': NotRequired[Union[bool, None]],
    'matchCase': NotRequired[Union[bool, None]],
})

Condition = TypedDict('Condition', {
    'variable': str,
    'operator': 'ConditionOperator',
    'value': Union[float, str, int, bool, list[Union[float, str, int, bool]]],
})

ConditionJoin = Literal['all', 'any']

ConditionOperator = Literal['eq', 'ne', 'gt', 'lt', 'ge', 'le', 'in', 'not_in']

ConditionalCandidate = TypedDict('ConditionalCandidate', {
    'sourceField': str,
    'targetField': str,
    'sourceValues': list[str],
    'allowedValues': list[str],
    'support': int,
    'violationRate': float,
    'confidence': float,
})

ConditionalsFact = TypedDict('ConditionalsFact', {
    'rules': list['RelationshipRule'],
    'candidates': list['ConditionalCandidate'],
})

ConnectorType = Union['SqlConnectorType', Literal['MongoDB', 'S3', 'Google Cloud Storage', 'Google Drive', 'SharePoint', 'Snowflake', 'Redshift', 'BigQuery', 'Databricks', 'Azure Synapse', 'Azure Data Lake', 'Salesforce', 'Hubspot', 'NetSuite', 'Kafka', 'REST API']]

ConnectorWriteMode = Union['WriteMode', Literal['replace']]

ContainerVersionSetting = TypedDict('ContainerVersionSetting', {
    'containerId': str,
    'recipeId': str,
    'mode': 'VersionFollowMode',
    'versionId': NotRequired[Union[str, None]],
})

ContainerVersionSettingBody = TypedDict('ContainerVersionSettingBody', {
    'mode': 'VersionFollowMode',
    'versionId': NotRequired[Union[str, None]],
})

CreateChecked = TypedDict('CreateChecked', {
    'recipe': Any,
    'warnings': list[Any],
})

CreateFromVersionRequest = TypedDict('CreateFromVersionRequest', {
    'versionId': str,
    'name': NotRequired[Union[str, None]],
    'deferFirstVersion': NotRequired[Union[bool, None]],
})

CumulativeOperation = TypedDict('CumulativeOperation', {
    'type': NotRequired[Literal['CUMULATIVE']],
    'timeColumn': str,
    'columns': list[str],
    'partitionColumns': NotRequired[list[str]],
    'outputSuffix': NotRequired[str],
    'replaceColumns': NotRequired[bool],
})

CyclicAggregateOperation = TypedDict('CyclicAggregateOperation', {
    'type': NotRequired[Literal['CYCLIC_AGGREGATE']],
    'timeColumn': str,
    'cycleComponent': 'CyclicComponent',
    'aggregations': list['AggregationFunction'],
    'timezone': NotRequired[Union[str, None]],
})

CyclicComponent = Literal['second_in_minute', 'minute_in_hour', 'hour_of_day', 'day_of_week', 'day_of_month', 'week_of_year', 'month_of_year', 'quarter_of_year']

CyclicPattern = TypedDict('CyclicPattern', {
    'cycle': 'CyclicComponent',
    'activeIndices': NotRequired[list[int]],
    'inactiveIndices': NotRequired[list[int]],
    'densityByIndex': NotRequired[dict[str, Any]],
    'aggByIndex': NotRequired[Union[dict[str, Any], None]],
    'column': NotRequired[Union[str, None]],
    'shape': NotRequired[Union['CyclicShape', None]],
    'coverageByIndex': NotRequired[Union[dict[str, Any], None]],
    'observedPeriods': NotRequired[Union[int, None]],
    'observationsPerIndex': NotRequired[Union[float, None]],
})

CyclicShape = Literal['calendar', 'window', 'seasonal', 'single_bucket']

DatasetDocument = TypedDict('DatasetDocument', {
    'id': str,
    'name': str,
    'description': NotRequired[Union[str, None]],
    'tags': NotRequired[Union[list[str], None]],
    'anchorConceptId': NotRequired[Union[str, None]],
})

DatasetDocumentResponse = TypedDict('DatasetDocumentResponse', {
    'data': 'DatasetDocument',
})

DatasetOutputSchema = TypedDict('DatasetOutputSchema', {
    'schemaEntries': list['TableColumn'],
})

DatasetOutputSchemaResponse = TypedDict('DatasetOutputSchemaResponse', {
    'data': 'DatasetOutputSchema',
})

DateDiffOperation = TypedDict('DateDiffOperation', {
    'type': NotRequired[Literal['DATE_DIFF']],
    'startColumn': str,
    'endColumn': str,
    'unit': NotRequired['DateDiffUnit'],
    'sign': NotRequired['DateDiffSign'],
    'outputColumn': NotRequired[Union[str, None]],
})

DateDiffSign = Literal['signed', 'absolute']

DateDiffUnit = Union['TimeUnit', Literal['seconds', 'weeks']]

DateOperator = Literal['Equal to', 'Before', 'After', 'Is Empty', 'Is not Empty']

DatetimeBasis = Literal['local', 'instant']

DatetimeRule = TypedDict('DatetimeRule', {
    'formats': list[str],
    'dayFirst': NotRequired[Union[bool, None]],
    'serial': NotRequired[Union['DatetimeSerial', None]],
    'combineWith': NotRequired[Union[str, None]],
})

DatetimeSerial = Literal['excel1900']

DecimalMark = Literal['.', ',']

DecodePatch = Union['DelimitedDecodePatch', 'WorkbookDecodePatch', 'JsonDecodePatch', 'ParquetDecodePatch', 'DocumentTableDecodePatch']

DelimitedDecodePatch = TypedDict('DelimitedDecodePatch', {
    'kind': Literal['delimited'],
    'encoding': NotRequired[Union['EncodingId', None]],
    'onInvalidBytes': NotRequired[Union['InvalidBytes', None]],
    'compression': NotRequired[Union['Compression', None]],
    'delimiter': NotRequired[Union[str, None]],
    'quote': NotRequired[Union[str, None]],
    'lenientQuotes': NotRequired[Union[bool, None]],
    'escape': NotRequired[Union[str, None]],
    'comment': NotRequired[Union[str, None]],
    'lineEnd': NotRequired[Union['LineEnd', None]],
})

DerivationsFact = TypedDict('DerivationsFact', {
    'derived': list['DerivedColumnFact'],
    'identities': list['DerivedIdentityFact'],
})

DerivedColumnFact = TypedDict('DerivedColumnFact', {
    'nCofinite': int,
    'nExact': int,
    'exactShare': float,
    'target': str,
    'derivedType': 'DerivedType',
    'sourceColumns': list[str],
    'expression': str,
    'lag': NotRequired[Union[int, None]],
    'cumulativeDirection': NotRequired[Union[str, None]],
    'component': NotRequired[Union[str, None]],
})

DerivedIdentityFact = TypedDict('DerivedIdentityFact', {
    'nCofinite': int,
    'nExact': int,
    'exactShare': float,
    'columns': list[str],
    'whole': str,
    'parts': list[str],
    'form': 'IdentityForm',
    'expression': str,
})

DerivedStep = TypedDict('DerivedStep', {
    'type': str,
    'config': Any,
    'origin': 'DerivedStepOrigin',
    'reason': 'DerivedStepReason',
})

DerivedStepFact = TypedDict('DerivedStepFact', {
    'field': str,
    'value': NotRequired[Any],
})

DerivedStepOrigin = Literal['rule', 'concept', 'default']

DerivedStepReason = TypedDict('DerivedStepReason', {
    'conceptId': NotRequired[Union[str, None]],
    'fact': NotRequired[Union['DerivedStepFact', None]],
    'rung': 'Rung',
    'columns': NotRequired[Union[dict[str, Any], None]],
})

DerivedType = Literal['manual', 'datetime_component', 'lag', 'cumulative', 'step_change', 'algebraic_identity', 'complement', 'ratio', 'view_operation', 'array_component']

DetectedGrain = TypedDict('DetectedGrain', {
    'time': NotRequired[Union[str, None]],
    'entities': NotRequired[list[str]],
    'shape': NotRequired[Union['GrainShape', None]],
    'duplicates': int,
    'cadence': NotRequired[Union['CadenceFact', None]],
    'alternativeKeys': NotRequired[Union[list[list[str]], None]],
    'hints': NotRequired[Union['GrainHints', None]],
    'aliases': NotRequired[Union[list[str], None]],
    'displayAlias': NotRequired[Union[str, None]],
    'tied': NotRequired[Union[bool, None]],
    'searchTruncated': NotRequired[Union[bool, None]],
    'identicalRowCopies': NotRequired[Union[int, None]],
    'margin': NotRequired[Union[float, None]],
    'finding': NotRequired[Union['Finding', None]],
})

DiffOperation = TypedDict('DiffOperation', {
    'type': NotRequired[Literal['DIFF']],
    'timeColumn': str,
    'columns': list[str],
    'partitionColumns': NotRequired[list[str]],
    'outputSuffix': NotRequired[str],
    'replaceColumns': NotRequired[bool],
})

DigestInputs = TypedDict('DigestInputs', {
    'scheme': 'DigestScheme',
    'concepts': dict[str, Any],
})

DigestScheme = Literal['concept']

DigitGrouping = Union['DecimalMark', Literal[' ', "'", 'none']]

DigitalTwinType = Literal['static', 'temporal', 'multi-environment-temporal', 'multi-environment-static']

DistinctFact = TypedDict('DistinctFact', {
    'count': int,
    'exact': bool,
    'relativeError': NotRequired[Union[float, None]],
})

DocumentTableDecodePatch = TypedDict('DocumentTableDecodePatch', {
    'kind': Literal['documentTable'],
    'tableIndex': NotRequired[Union[int, None]],
})

DocumentVersionRef = TypedDict('DocumentVersionRef', {
    'documentId': str,
    'versionId': str,
    'acceptedColumns': NotRequired[Union['SchemaDiff', None]],
})

Draft = TypedDict('Draft', {
    'steps': list[Any],
    'prepOverrides': NotRequired[dict[str, Any]],
    'plan': list['DerivedStep'],
    'ontologyVersion': int,
})

DropColumnsOperation = TypedDict('DropColumnsOperation', {
    'type': NotRequired[Literal['DROP_COLUMNS']],
    'columns': list[str],
})

DropNullsOperation = TypedDict('DropNullsOperation', {
    'type': NotRequired[Literal['DROP_NULLS']],
    'axis': NotRequired[Literal['rows', 'empty_columns']],
    'column': NotRequired[Union[str, None]],
    'columns': NotRequired[list[str]],
    'nullThresholdPercent': NotRequired[float],
})

DroppedColumnsParam = TypedDict('DroppedColumnsParam', {
    'stepIndex': int,
    'columns': list[str],
})

DuplicateNames = Literal['suffix']

EdgeAttribute = TypedDict('EdgeAttribute', {
    'column': str,
    'conceptId': NotRequired[Union[str, None]],
    'unit': NotRequired[Union[str, None]],
})

EncodingId = Literal['utf-8', 'utf-8-sig', 'utf-16le', 'utf-16be', 'windows-1252', 'iso-8859-1', 'iso-8859-15', 'shift_jis', 'euc-jp', 'gb18030', 'big5', 'euc-kr', 'windows-1250', 'windows-1251', 'koi8-r', 'macintosh', 'cp437', 'cp950', 'utf-32le', 'utf-32be']

EntityProfile = TypedDict('EntityProfile', {
    'entity': list[str],
    'stepSeconds': NotRequired[Union[float, None]],
    'trend': NotRequired[Union['TrendFact', None]],
    'seasonalPeriods': NotRequired[list['SeasonalPeriod']],
    'missing': NotRequired[list['CyclicPattern']],
})

EntityProfilesFact = TypedDict('EntityProfilesFact', {
    'measure': str,
    'cycles': NotRequired[list['CyclicComponent']],
    'entities': int,
    'profiled': int,
    'profiles': NotRequired[Union[list['EntityProfile'], None]],
    'ref': NotRequired[Union[str, None]],
})

ErrorCandidate = TypedDict('ErrorCandidate', {
    'kind': str,
    'id': str,
    'name': str,
    'score': NotRequired[float],
    'syntax': NotRequired[Union[str, None]],
})

ExactMatchKey = TypedDict('ExactMatchKey', {
    'leftField': str,
    'rightField': str,
})

ExactStrategy = TypedDict('ExactStrategy', {
    'type': NotRequired[Literal['exact']],
})

ExtractionStatus = Literal['pending', 'extracting', 'completed', 'failed']

Extremum = Literal['min', 'max']

FactBin = TypedDict('FactBin', {
    'low': str,
    'high': str,
    'count': int,
})

FactConflict = TypedDict('FactConflict', {
    'fact': 'FactName',
    'stated': Any,
    'statedHow': 'FactHow',
    'measured': Any,
    'measuredHow': 'FactHow',
    'rows': NotRequired[Union[int, None]],
    'examples': NotRequired[list[str]],
})

FactHow = TypedDict('FactHow', {
    'kind': 'FactHowKind',
    'method': NotRequired[Union[str, None]],
    'rows': NotRequired[Union[int, None]],
    'from': NotRequired[Union['FactOrigin', None]],
    'step': NotRequired[Union[int, None]],
    'stepType': NotRequired[Union[str, None]],
    'rung': NotRequired[Union['Rung', None]],
    'by': NotRequired[Union[str, None]],
    'at': NotRequired[Union[str, None]],
    'reason': NotRequired[Union[str, None]],
})

FactHowKind = Literal['exact', 'sampled', 'inherited', 'reused', 'computing', 'failed', 'stated', 'declared', 'overridden', 'default']

FactName = Literal['rows', 'grain', 'type', 'nulls', 'distinct', 'key', 'range', 'levels', 'fewValues', 'constant', 'empty', 'tooSparse', 'wholeValued', 'neverNegative', 'unit', 'role', 'measureKind', 'monotone', 'cadence', 'seasonalPeriods', 'fill', 'distribution', 'quantiles', 'topValues', 'mean', 'spread', 'textKinds', 'jsonShape', 'valueClass', 'changeRate', 'outliers', 'placeType', 'derivedRelations', 'keySketch', 'duplicateRows', 'sentinel', 'zeros', 'placeShapes', 'lengths', 'interval', 'trend', 'gaps', 'recordingCalendar', 'dutyCycles', 'seasonalWindows', 'entityProfiles', 'elementType', 'elementOccurences', 'sizeDistribution', 'jsonObjectFraction', 'unparsedFormat', 'elementRange', 'elementMean', 'conditionals', 'derivations']

FactOrigin = TypedDict('FactOrigin', {
    'tableId': str,
    'stateId': str,
    'column': NotRequired[Union[str, None]],
})

FactTier = Literal['mandatory', 'optional']

FactsBasis = Literal['dataVersion', 'outputFingerprint', 'pinRoot']

FactsBySplit = TypedDict('FactsBySplit', {
    'training': NotRequired[Union['SplitFacts', None]],
})

FactsKey = TypedDict('FactsKey', {
    'basis': 'FactsBasis',
    'id': str,
    'method': str,
})

FactsProgress = TypedDict('FactsProgress', {
    'pass': 'FactsProgressPass',
    'done': int,
    'of': int,
    'rowsRead': int,
    'rowsOf': NotRequired[Union[int, None]],
})

FactsProgressPass = Union['FactTier', Literal['seasonal']]

FactsRun = TypedDict('FactsRun', {
    'runId': str,
    'startedAt': str,
    'heartbeatAt': str,
    'finishedAt': NotRequired[Union[str, None]],
    'engine': str,
})

FactsStatus = Literal['queued', 'measuring', 'mandatory', 'complete', 'failed', 'notMeasured']

Filter = TypedDict('Filter', {
    'column': str,
    'comparisonOperator': 'ComparisonOperator',
    'value': Union[str, int, float, bool, list[Union[str, int, float, bool]]],
    'correctType': bool,
})

FilterGroup = TypedDict('FilterGroup', {
    'booleanOperator': 'LogicalOperator',
    'filters': list['FilterGroupFiltersItem'],
})

FilterGroupFiltersItem = Union['Filter', 'FilterGroup']

FilterOperation = TypedDict('FilterOperation', {
    'type': NotRequired[Literal['FILTER']],
    'filterGroup': 'FilterGroupFiltersItem',
    'emptyMatchesNotEqual': NotRequired[Union[bool, None]],
    'matchCase': NotRequired[Union[bool, None]],
})

Finding = TypedDict('Finding', {
    'field': str,
    'column': NotRequired[Union[str, None]],
    'kind': 'FindingKind',
    'attention': NotRequired['FindingAttention'],
    'count': NotRequired[Union[int, None]],
    'samples': NotRequired[Union[list[str], None]],
    'message': str,
    'detail': NotRequired[Union[str, None]],
    'fix': NotRequired[Union['ReadingPatch', None]],
    'orphaned': NotRequired[Union['ColumnPatch', None]],
    'documentVersionId': NotRequired[Union[str, None]],
})

FindingAttention = Literal['problem', 'note']

FindingKind = Union[Literal['guess', 'tie', 'mixedScale', 'fractional', 'overrideOrphaned', 'formula', 'conflict', 'budget', 'unmeasured'], 'CellOutcomeKind']

FittedParam = TypedDict('FittedParam', {
    'stepIndex': int,
    'type': str,
    'column': str,
    'statistic': 'FittedStatistic',
    'fillValue': NotRequired[Any],
    'lowerQuantile': NotRequired[Union[float, None]],
    'upperQuantile': NotRequired[Union[float, None]],
    'lower': NotRequired[Union[float, None]],
    'upper': NotRequired[Union[float, None]],
})

FittedStatistic = Literal['mean', 'median', 'mode', 'quantile']

FollowPin = Union['LatestPin', 'PinnedPin']

Fractional = Union[Literal['keepDecimal', 'round'], 'Overrun']

FrequencyAnalysisOperation = TypedDict('FrequencyAnalysisOperation', {
    'type': NotRequired[Literal['FREQUENCY_ANALYSIS']],
    'timeColumn': str,
    'valueColumns': list[str],
    'method': 'FrequencyMethod',
    'windowFunction': NotRequired['FrequencyWindowFunction'],
    'windowSize': NotRequired[Union[int, None]],
    'overlap': NotRequired[float],
    'samplingRateHz': NotRequired[Union[float, None]],
    'outputFormat': 'FrequencyOutputFormat',
    'frequencyRange': NotRequired[Union['FrequencyRange', None]],
    'frequencyUnit': NotRequired['FrequencyUnit'],
})

FrequencyMethod = Literal['fft', 'welch']

FrequencyOutputFormat = Literal['spectrogram', 'time_frequency_long']

FrequencyRange = TypedDict('FrequencyRange', {
    'minHz': NotRequired[Union[float, None]],
    'maxHz': NotRequired[Union[float, None]],
})

FrequencyUnit = Literal['hz', 'per_minute', 'per_hour', 'per_day', 'per_week', 'per_month', 'per_year']

FrequencyWindowFunction = Literal['hann', 'hamming', 'blackman', 'rectangular']

FreshnessStatus = Literal['fresh', 'stale', 'unknown']

GapFact = TypedDict('GapFact', {
    'granularity': NotRequired[Union[str, None]],
    'validGranularities': NotRequired[Union[list[str], None]],
    'calendarAdjusted': NotRequired[bool],
    'rawGapCount': NotRequired[Union[int, None]],
    'expectedIntervalSeconds': NotRequired[Union[float, None]],
    'p50GapSeconds': NotRequired[Union[float, None]],
    'p95GapSeconds': NotRequired[Union[float, None]],
    'p99GapSeconds': NotRequired[Union[float, None]],
    'maxGapSeconds': NotRequired[Union[float, None]],
    'gapCount': NotRequired[Union[int, None]],
    'largestGapStart': NotRequired[Union[str, None]],
})

GazetteerRead = TypedDict('GazetteerRead', {
    'sidecarKey': str,
    'dataVersion': NotRequired[Union[str, None]],
})

Grain = TypedDict('Grain', {
    'time': NotRequired[Union[str, None]],
    'entities': NotRequired[list[str]],
    'granularity': NotRequired[Union[str, None]],
    'orderKey': NotRequired[list[str]],
    'timeInGrain': NotRequired[bool],
    'shape': NotRequired[Union['GrainShape', None]],
    'granularitySource': NotRequired[Union[Literal['declared', 'detected'], None]],
    'cadence': NotRequired[Union['CadenceFact', None]],
    'duplicates': NotRequired[Union[int, None]],
})

GrainHints = TypedDict('GrainHints', {
    'time': NotRequired[list[str]],
    'entity': NotRequired[list[str]],
})

GrainShape = Literal['panel', 'series', 'event_log', 'cross_section']

Granularity = Literal['nanosecond', 'microsecond', 'millisecond', 'second', 'minute', 'hour', 'day', 'week', 'month', 'quarter', 'year']

GranularityStrategy = TypedDict('GranularityStrategy', {
    'type': NotRequired[Literal['granularity']],
    'granularity': 'Granularity',
})

HeaderAtRow = TypedDict('HeaderAtRow', {
    'by': Literal['row'],
    'row': int,
})

HeaderByLabels = TypedDict('HeaderByLabels', {
    'by': Literal['labels'],
    'labels': list[str],
})

HeaderLocator = Union['HeaderByLabels', 'HeaderAtRow', 'NoHeader']

HeldTargets = TypedDict('HeldTargets', {
    'holder': 'PinHolder',
    'targets': list['Receipt'],
})

HolderContainer = TypedDict('HolderContainer', {
    'kind': 'HolderContainerKind',
    'name': NotRequired[Union[str, None]],
    'running': bool,
    'reads': bool,
})

HolderContainerKind = Literal['dataset', 'export']

HoldersResponse = TypedDict('HoldersResponse', {
    'target': 'Receipt',
    'holders': list['PinHolder'],
})

HoldoutParams = TypedDict('HoldoutParams', {
    'mode': str,
    'fraction': float,
    'seed': int,
    'rows': int,
})

HoldoutSetting = TypedDict('HoldoutSetting', {
    'fraction': float,
    'seed': int,
})

HotReads = TypedDict('HotReads', {
    'count': int,
    'windowStart': str,
})

IdentityForm = Literal['sum', 'product', 'ratio']

IdentityOperator = Literal['multiply', 'subtract', 'divide']

ImputeChange = TypedDict('ImputeChange', {
    'column': str,
    'method': 'ImputeMethodType',
    'fillValue': NotRequired[Union[str, int, float, bool, None]],
    'fittedValue': NotRequired[Union[float, None]],
    'orderBy': NotRequired[Union[str, None]],
    'partitionBy': NotRequired[Union[list[str], None]],
    'withinReadings': NotRequired[Union[bool, None]],
})

ImputeMethodType = Literal['mean', 'median', 'mode', 'constant', 'backward', 'forward', 'interpolate', 'zero', 'legacySentinel']

ImputeNullsOperation = TypedDict('ImputeNullsOperation', {
    'type': NotRequired[Literal['IMPUTE_NULLS']],
    'method': NotRequired[Union['ImputeMethodType', None]],
    'column': NotRequired[Union[str, None]],
    'fillValue': NotRequired[Union[str, int, float, bool, None]],
    'imputations': NotRequired[Union[list['ImputeChange'], None]],
    'groupBy': NotRequired[Union[list[str], None]],
    'orderBy': NotRequired[Union[str, None]],
    'partitionBy': NotRequired[Union[list[str], None]],
})

InUseBlocker = TypedDict('InUseBlocker', {
    'id': str,
    'name': str,
})

IntervalFact = TypedDict('IntervalFact', {
    'steps': int,
    'size': float,
    'differing': int,
    'equal': bool,
})

IntervalStrategy = TypedDict('IntervalStrategy', {
    'type': NotRequired[Literal['interval']],
    'leftEndColumn': str,
})

InvalidBytes = Literal['refuse', 'quarantineRows']

JobProblem = TypedDict('JobProblem', {
    'code': str,
    'detail': NotRequired[Union[str, None]],
})

JobState = Union['VersionState', 'StoppedOutcome']

JobStatus = TypedDict('JobStatus', {
    'jobId': str,
    'state': 'JobState',
    'version': NotRequired[Union['TableStateRecord', None]],
    'problem': NotRequired[Union['JobProblem', None]],
})

JoinColumnPair = TypedDict('JoinColumnPair', {
    'leftField': str,
    'rightField': str,
})

JoinConflictResolution = Literal['keep_left', 'keep_right', 'prefix', 'suffix']

JoinOperation = TypedDict('JoinOperation', {
    'type': NotRequired[Literal['JOIN']],
    'joinType': 'JoinType',
    'columnPairs': NotRequired[list['JoinColumnPair']],
    'leftField': NotRequired[Union[str, None]],
    'rightField': NotRequired[Union[str, None]],
    'conflictResolution': NotRequired['JoinConflictResolution'],
    'leftPrefix': NotRequired[Union[str, None]],
    'rightPrefix': NotRequired[Union[str, None]],
    'exactKeys': NotRequired[Union[bool, None]],
    'keysFirst': NotRequired[Union[bool, None]],
    'rightSuffix': NotRequired[Union[str, None]],
    'rightRenames': NotRequired[Union[dict[str, Any], None]],
})

JoinType = Union['SourceJoinType', Literal['right', 'full']]

JsonArrays = Literal['json', 'explode']

JsonDecodePatch = TypedDict('JsonDecodePatch', {
    'kind': Literal['json'],
    'encoding': NotRequired[Union['EncodingId', None]],
    'compression': NotRequired[Union['Compression', None]],
    'orient': NotRequired[Union['JsonOrient', None]],
    'recordPath': NotRequired[Union[list[str], None]],
    'arrays': NotRequired[Union['JsonArrays', None]],
})

JsonFlattenOperation = TypedDict('JsonFlattenOperation', {
    'type': NotRequired[Literal['JSON_FLATTEN']],
    'column': str,
    'maxColumns': NotRequired[int],
    'separator': NotRequired[str],
    'dropSource': NotRequired[bool],
})

JsonOrient = Literal['records', 'lines', 'columns', 'index', 'split', 'values']

KeepType = Literal['first', 'last']

KeyFact = TypedDict('KeyFact', {
    'unique': bool,
    'duplicateKeys': int,
    'examples': NotRequired[list[str]],
})

KeyRange = TypedDict('KeyRange', {
    'min': Any,
    'max': Any,
})

KeySketchFact = TypedDict('KeySketchFact', {
    'values': int,
    'truncated': bool,
    'sketch': NotRequired[Union[str, None]],
    'ref': NotRequired[Union[str, None]],
})

LabelHierarchy = Literal['indent', 'bold']

LatestPin = TypedDict('LatestPin', {
    'kind': Literal['latest'],
})

Layout = Union['TableLayout', 'UnpivotLayout', 'MatrixLayout', 'ColumnLayout']

LegacyStateOrigin = Union[Literal['upload', 'sync', 'extraction', 'backfill', 'tag', 'buffer'], 'ConnectorWriteMode']

LengthsFact = TypedDict('LengthsFact', {
    'distinct': int,
    'median': float,
})

LevelsFact = TypedDict('LevelsFact', {
    'count': int,
    'over': bool,
    'values': NotRequired[Union[list['ValueCount'], None]],
    'ref': NotRequired[Union[str, None]],
})

LimitOperation = TypedDict('LimitOperation', {
    'type': NotRequired[Literal['LIMIT']],
    'n': int,
    'offset': NotRequired[int],
})

LineEnd = Literal['auto', 'lf', 'crlf', 'cr']

LinkSourcesRequest = TypedDict('LinkSourcesRequest', {
    'sourceIds': list[str],
    'parentSourceId': NotRequired[Union[str, None]],
})

LinkSourcesRequestBody = TypedDict('LinkSourcesRequestBody', {
    'sourceIds': list[str],
    'parentSourceId': NotRequired[Union[str, None]],
})

LinkSourcesResponse = TypedDict('LinkSourcesResponse', {
    'data': 'LinkSourcesResult',
})

LinkSourcesResult = TypedDict('LinkSourcesResult', {
    'linked': int,
    'alreadyLinked': int,
    'adoptionFailed': NotRequired[Union[bool, None]],
})

LocationAdminLevel = Union[Literal['continent', 'postal_code'], 'MapLevel']

LocationType = Union[Literal['latitude', 'longitude', 'coordinate', 'postal_code', 'address', 'airport_code', 'unlocode'], 'MapLevel', 'LocationAdminLevel']

LogicalOperator = Literal['AND', 'OR']

MapCategoriesOperation = TypedDict('MapCategoriesOperation', {
    'type': NotRequired[Literal['MAP_CATEGORIES']],
    'column': str,
    'mapping': dict[str, Any],
    'defaultValue': NotRequired[Union[str, None]],
})

MapEdges = TypedDict('MapEdges', {
    'anchorConceptId': str,
    'entityColumn': str,
    'table': 'Receipt',
    'from': str,
    'to': str,
    'fromConceptId': NotRequired[Union[str, None]],
    'toConceptId': NotRequired[Union[str, None]],
    'id': NotRequired[Union[str, None]],
    'directed': bool,
    'attributes': NotRequired[list['EdgeAttribute']],
    'rows': int,
})

MapLevel = Literal['country', 'region', 'county', 'city']

MaterialiseDecision = TypedDict('MaterialiseDecision', {
    'form': 'PreparedForm',
    'reason': 'MaterialiseReason',
})

MaterialiseReason = Literal['belowThreshold', 'aboveThreshold', 'alwaysMaterialise', 'neverMaterialise', 'ceilingHit', 'collected', 'rematerialised']

MatrixLayout = TypedDict('MatrixLayout', {
    'kind': Literal['matrix'],
    'labelHeaders': list[str],
    'labelOffsets': list[int],
    'hierarchy': NotRequired[Union['LabelHierarchy', None]],
    'pivotLabels': list[str],
    'broadcastLabels': list[str],
})

MeasureKind = Literal['flow', 'level', 'cumulative', 'stock']

MeasureKindFact = TypedDict('MeasureKindFact', {
    'kind': 'MeasureKind',
    'evidence': str,
})

Measuring = TypedDict('Measuring', {
    'columns': list['ColumnMeasure'],
    'draftStateId': NotRequired[Union[str, None]],
    'noDraft': NotRequired[Union['NoDraftReason', None]],
})

MedianOrCount = Literal['median', 'count']

MembershipOperator = Literal['Is one of', 'Is not one of']

MethodChange = TypedDict('MethodChange', {
    'previousMethod': str,
    'changed': NotRequired[list['FactName']],
})

MetricRollup = Union[Literal['sum', 'mean'], 'Extremum']

MonotoneDirection = Literal['increasing', 'decreasing']

MonotoneFact = TypedDict('MonotoneFact', {
    'direction': NotRequired[Union['MonotoneDirection', None]],
    'pairs': int,
    'exceptions': int,
    'resets': int,
    'perEntity': bool,
    'examples': NotRequired[list[str]],
})

MultiMatchStrategy = Union['KeepType', Literal['aggregate']]

NanFillStrategy = Literal['forward', 'interpolate', 'zero', 'drop', 'undefined', 'constant']

NativeQueryOperation = TypedDict('NativeQueryOperation', {
    'type': NotRequired[Literal['NATIVE_QUERY']],
    'connectorId': str,
    'dialect': 'ConnectorType',
    'sql': str,
    'reason': str,
})

NewColumnDefinition = TypedDict('NewColumnDefinition', {
    'name': str,
    'pattern': NotRequired[Union[str, None]],
})

NoDraftReason = Literal['nothingChanged', 'liveSource', 'noVersion', 'versionHolds', 'draftFailed']

NoHeader = TypedDict('NoHeader', {
    'by': Literal['none'],
})

NormalizeNumericMethodType = Literal['min_max', 'z_score']

NormalizeNumericOperation = TypedDict('NormalizeNumericOperation', {
    'type': NotRequired[Literal['NORMALIZE_NUMERIC']],
    'column': str,
    'method': NotRequired['NormalizeNumericMethodType'],
})

NotMeasuredReason = Literal['internal']

NullBase = Literal['default', 'none']

NullRule = TypedDict('NullRule', {
    'use': 'NullBase',
    'add': list[str],
    'remove': list[str],
})

NumberBounds = Literal['null', 'value']

NumberOperator = Union['BooleanOperator', Literal['Less than', 'Greater than', 'Less than or equal to', 'Greater than or equal to']]

NumberRanges = Literal['null', 'low', 'mid', 'high', 'category']

NumberRule = TypedDict('NumberRule', {
    'decimalMark': 'DecimalMark',
    'grouping': 'DigitGrouping',
    'percent': 'PercentScale',
    'bareNumbers': NotRequired[Union['PercentScale', None]],
    'currency': NotRequired[Union[str, None]],
    'suffixes': bool,
    'accounting': bool,
    'trailingMinus': bool,
    'fractions': bool,
    'bounds': 'NumberBounds',
    'ranges': 'NumberRanges',
    'unitInValue': bool,
    'trailingText': 'TrailingText',
    'trailingWords': NotRequired[Union[str, None]],
})

ObservedRange = TypedDict('ObservedRange', {
    'min': NotRequired[Union[str, None]],
    'max': NotRequired[Union[str, None]],
})

OnStale = Literal['proceed', 'rebuild', 'fail']

OnUnreadable = Literal['null', 'keepText']

Operation = TypedDict('Operation', {
    'id': str,
    'sourceId': str,
    'config': 'OperationConfig',
    'label': NotRequired[Union[str, None]],
    'origin': NotRequired[Union['StepOrigin', None]],
})

OperationConfig = Union['FilterOperation', 'AggregateOperation', 'TimeSeriesAggregateOperation', 'JoinOperation', 'TimeSeriesJoinOperation', 'ConcatenateOperation', 'SortOperation', 'SQLQueryOperation', 'SplitColumnOperation', 'DropColumnsOperation', 'RemoveDuplicatesOperation', 'ImputeNullsOperation', 'DropNullsOperation', 'ReplaceValuesOperation', 'ReplaceTypeOperation', 'ClipOutliersOperation', 'NormalizeNumericOperation', 'MapCategoriesOperation', 'TransposeOperation', 'FrequencyAnalysisOperation', 'CyclicAggregateOperation', 'DiffOperation', 'DateDiffOperation', 'CumulativeOperation', 'ArrayDecomposeOperation', 'ArrayConsolidateOperation', 'ArrayExplodeOperation', 'ArrayAggregateOperation', 'JsonFlattenOperation', 'NativeQueryOperation', 'SelectColumnsOperation', 'RenameColumnsOperation', 'LimitOperation', 'SampleOperation', 'ComputeOperation', 'WindowOperation']

OriginVersion = TypedDict('OriginVersion', {
    'documentVersionId': NotRequired[Union[str, None]],
    'packageVersion': NotRequired[Union[str, None]],
    'recipeId': NotRequired[Union[str, None]],
    'revision': NotRequired[Union[int, None]],
    'documents': NotRequired[Union[list['DocumentVersionRef'], None]],
    'readingRevision': NotRequired[Union[int, None]],
})

OutputRequestEvent = Union[Literal['output', 'buffer'], 'ConnectorWriteMode']

Overrun = Literal['truncate', 'refuse']

ParquetDecodePatch = TypedDict('ParquetDecodePatch', {
    'kind': Literal['parquet'],
})

PercentScale = Literal['ratio', 'points']

PhysicalBinary = TypedDict('PhysicalBinary', {
    'kind': Literal['binary'],
})

PhysicalBoolean = TypedDict('PhysicalBoolean', {
    'kind': Literal['boolean'],
})

PhysicalDate = TypedDict('PhysicalDate', {
    'kind': Literal['date'],
})

PhysicalDecimal = TypedDict('PhysicalDecimal', {
    'kind': Literal['decimal'],
    'precision': int,
    'scale': int,
})

PhysicalDuration = TypedDict('PhysicalDuration', {
    'kind': Literal['duration'],
    'unit': 'PhysicalTimeUnit',
})

PhysicalFloat = TypedDict('PhysicalFloat', {
    'kind': Literal['float'],
    'bits': Literal[32, 64],
})

PhysicalInt = TypedDict('PhysicalInt', {
    'kind': Literal['int'],
    'bits': Literal[8, 16, 32, 64],
    'signed': bool,
})

PhysicalList = TypedDict('PhysicalList', {
    'kind': Literal['list'],
    'element': 'PhysicalType',
})

PhysicalTime = TypedDict('PhysicalTime', {
    'kind': Literal['time'],
    'unit': 'PhysicalTimeUnit',
})

PhysicalTimeUnit = Literal['s', 'ms', 'us', 'ns']

PhysicalTimestamp = TypedDict('PhysicalTimestamp', {
    'kind': Literal['timestamp'],
    'unit': 'PhysicalTimeUnit',
    'zone': NotRequired[Union[str, None]],
})

PhysicalType = Union['PhysicalInt', 'PhysicalFloat', 'PhysicalDecimal', 'PhysicalBoolean', 'PhysicalUtf8', 'PhysicalBinary', 'PhysicalDate', 'PhysicalTime', 'PhysicalTimestamp', 'PhysicalDuration', 'PhysicalList']

PhysicalUtf8 = TypedDict('PhysicalUtf8', {
    'kind': Literal['utf8'],
})

PinHolder = TypedDict('PinHolder', {
    'kind': 'PinHolderKind',
    'id': str,
})

PinHolderKind = Literal['recipeVersion', 'recipe', 'twinVersion', 'container', 'keepMaterialised']

PinReleaseRequest = TypedDict('PinReleaseRequest', {
    'holder': 'PinHolder',
    'target': NotRequired[Union['Receipt', None]],
})

PinRequest = TypedDict('PinRequest', {
    'target': 'Receipt',
    'holder': 'PinHolder',
})

PinnedPin = TypedDict('PinnedPin', {
    'kind': Literal['pinned'],
    'versionId': str,
})

PlaceShapesFact = TypedDict('PlaceShapesFact', {
    'values': int,
    'latitude': NotRequired[Union[int, None]],
    'longitude': NotRequired[Union[int, None]],
    'fractional': NotRequired[Union[int, None]],
    'coordinatePair': NotRequired[Union[int, None]],
    'dms': NotRequired[Union[int, None]],
    'postalCode': NotRequired[Union[int, None]],
    'address': NotRequired[Union[int, None]],
    'digit': NotRequired[Union[int, None]],
    'country': NotRequired[Union[int, None]],
    'region': NotRequired[Union[int, None]],
    'continent': NotRequired[Union[int, None]],
})

PlaceValue = TypedDict('PlaceValue', {
    'value': str,
    'count': NotRequired[Union[int, None]],
})

PlanCheck = TypedDict('PlanCheck', {
    'ok': bool,
    'message': str,
    'step': 'PlanStep',
})

PlanColumn = TypedDict('PlanColumn', {
    'conceptId': str,
    'name': str,
    'role': 'PlanColumnRole',
    'source': NotRequired[Union[str, None]],
    'arrives': 'PlanColumnArrival',
    'repeatedAcross': NotRequired[list[str]],
    'kind': NotRequired[Union['PlanColumnKind', None]],
    'aggregation': NotRequired[Union['PlanColumnAggregation', None]],
    'derivedAggregation': NotRequired[Union['PlanColumnAggregation', None]],
    'reason': NotRequired[str],
    'included': NotRequired[bool],
})

PlanColumnAggregation = Literal['sum', 'avg', 'last', 'min', 'max', 'count', 'first', 'formula', 'as_is']

PlanColumnArrival = Literal['native', 'rolled_up', 'attribute', 'recomputed']

PlanColumnKind = Literal['flow', 'level', 'cumulative', 'stock', 'metric', 'attribute', 'key']

PlanColumnRole = Literal['key', 'environment', 'rows', 'outcome', 'column']

PlanConceptReason = TypedDict('PlanConceptReason', {
    'conceptId': str,
    'name': str,
    'reason': str,
})

PlanCoverage = TypedDict('PlanCoverage', {
    'source': str,
    'from': str,
    'to': str,
    'outcome': bool,
})

PlanNote = TypedDict('PlanNote', {
    'code': 'PlanNoteCode',
    'message': str,
    'concepts': NotRequired[list[str]],
})

PlanNoteCode = Literal['untouched_by_filter', 'determined_anchor']

PlanOutcome = TypedDict('PlanOutcome', {
    'conceptId': str,
    'name': str,
    'kind': Literal['measure', 'metric'],
    'nativeGrain': NotRequired[list[str]],
    'sources': NotRequired[list[str]],
})

PlanResponse = TypedDict('PlanResponse', {
    'outcomes': NotRequired[list['PlanOutcome']],
    'anchorOptions': NotRequired[list['AnchorOption']],
    'coverage': NotRequired[list['PlanCoverage']],
    'shape': NotRequired[Union['PlanShape', None]],
    'columns': NotRequired[list['PlanColumn']],
    'collapsed': NotRequired[list['PlanConceptReason']],
    'unavailable': NotRequired[list['PlanConceptReason']],
    'warnings': NotRequired[list['PlanWarning']],
    'notes': NotRequired[list['PlanNote']],
    'checks': NotRequired[list['PlanCheck']],
    'sql': NotRequired[Union[str, None]],
    'spec': 'BuilderSpec',
    'errors': NotRequired[list['SpecProblem']],
})

PlanShape = TypedDict('PlanShape', {
    'kind': 'PlanShapeKind',
    'label': str,
    'rowEstimate': NotRequired[Union[int, None]],
    'rowEstimateExact': NotRequired[bool],
    'description': str,
    'environments': NotRequired[Union['ShapeEnvironments', None]],
    'steps': NotRequired[Union['ShapeSteps', None]],
    'rowAnchor': NotRequired[Union[str, None]],
    'twinType': 'DigitalTwinType',
})

PlanShapeKind = Literal['time_series', 'panel_time', 'cross_section', 'panel_static']

PlanSpan = TypedDict('PlanSpan', {
    'from': str,
    'to': str,
})

PlanStep = int

PlanWarning = TypedDict('PlanWarning', {
    'code': 'PlanWarningCode',
    'message': str,
})

PlanWarningCode = Literal['too_few_steps', 'too_few_rows', 'filters_leave_nothing', 'no_outcome_rows_in_range']

PrepOverride = Union[dict[str, Any], Literal[False]]

PrepOverrideRequest = TypedDict('PrepOverrideRequest', {
    'recipeId': str,
    'key': str,
    'value': 'PrepOverride',
})

PrepOverrideRequestBody = TypedDict('PrepOverrideRequestBody', {
    'value': 'PrepOverride',
})

PrepareRowsRequest = TypedDict('PrepareRowsRequest', {
    'versionId': str,
    'outputFingerprint': NotRequired[Union[str, None]],
    'pinned': NotRequired[Union[bool, None]],
    'columns': NotRequired[Union[list[str], None]],
    'rows': list[dict[str, Any]],
    'rowsFrom': NotRequired[Union['StateRowsRequest', None]],
})

PrepareRowsRequestBody = TypedDict('PrepareRowsRequestBody', {
    'outputFingerprint': NotRequired[Union[str, None]],
    'pinned': NotRequired[Union[bool, None]],
    'columns': NotRequired[Union[list[str], None]],
    'rows': list[dict[str, Any]],
    'rowsFrom': NotRequired[Union['StateRowsRequest', None]],
})

PrepareRowsResponse = TypedDict('PrepareRowsResponse', {
    'outputFingerprint': str,
    'columns': list[str],
    'rows': list['PreparedRow'],
    'rejected': list['RowRejection'],
    'ignoredColumns': list[str],
    'changes': list['CellChange'],
    'stateId': NotRequired[Union[str, None]],
    'nextOffset': NotRequired[Union[int, None]],
})

PreparedForm = Literal['materialised', 'pushdown']

PreparedInputColumn = TypedDict('PreparedInputColumn', {
    'name': str,
    'type': str,
})

PreparedOutput = TypedDict('PreparedOutput', {
    'fingerprint': str,
    'form': 'PreparedForm',
    'storageId': NotRequired[Union[str, None]],
    'maskStorageId': NotRequired[Union[str, None]],
    'observedColumns': NotRequired[Union[list[str], None]],
    'rowCount': NotRequired[Union[int, None]],
    'nullCounts': NotRequired[Union[dict[str, Any], None]],
    'bytes': NotRequired[Union[int, None]],
    'builtAt': str,
    'estimate': NotRequired[Union['ByteSize', None]],
    'actual': NotRequired[Union['ByteSize', None]],
    'decision': 'MaterialiseDecision',
    'note': NotRequired[Union[str, None]],
    'planRevision': str,
    'executionSemanticsVersion': str,
    'outputTypesRevision': NotRequired[Union[int, None]],
    'collectedAt': NotRequired[Union[str, None]],
    'hotReads': NotRequired[Union['HotReads', None]],
    'params': NotRequired[Union['PreparedParams', None]],
    'reproducible': NotRequired[Union[bool, None]],
})

PreparedParams = TypedDict('PreparedParams', {
    'inputColumns': list['PreparedInputColumn'],
    'fitted': list['FittedParam'],
    'droppedColumns': NotRequired[Union[list['DroppedColumnsParam'], None]],
    'categoryDomains': dict[str, Any],
    'stepCounts': list['StepCount'],
    'canonicalFindings': NotRequired[Union[list['CanonicalFinding'], None]],
    'tailStorageId': NotRequired[Union[str, None]],
    'tailRows': NotRequired[Union[int, None]],
    'holdout': NotRequired[Union['HoldoutParams', None]],
})

PreparedRow = TypedDict('PreparedRow', {
    'rowIndex': int,
    'values': dict[str, Any],
})

PreviewRequest = TypedDict('PreviewRequest', {
    'recipeId': str,
    'sampleRows': NotRequired[Union[int, None]],
    'rowLimit': NotRequired[Union[int, None]],
})

PreviewRequestBody = TypedDict('PreviewRequestBody', {
    'sampleRows': NotRequired[Union[int, None]],
    'rowLimit': NotRequired[Union[int, None]],
})

PreviewResponse = TypedDict('PreviewResponse', {
    'steps': list['StepResult'],
    'latestVersionId': NotRequired[Union[str, None]],
})

Principal = TypedDict('Principal', {
    'kind': 'PrincipalKind',
    'id': str,
})

PrincipalKind = Literal['user', 'key', 'system']

PublicAnchorSqlDataset = TypedDict('PublicAnchorSqlDataset', {
    'name': str,
    'anchorSql': str,
})

PublicAnchorSqlDatasetBody = TypedDict('PublicAnchorSqlDatasetBody', {
    'name': str,
    'anchorSql': str,
})

PublicDatasetCreate = TypedDict('PublicDatasetCreate', {
    'name': str,
    'sources': list['PublicRecipeSource'],
    'operations': list['Operation'],
    'description': NotRequired[Union[str, None]],
    'tags': NotRequired[Union[list[str], None]],
    'anchorConceptId': NotRequired[Union[str, None]],
})

PublicDatasetCreateBody = TypedDict('PublicDatasetCreateBody', {
    'name': str,
    'sources': list['PublicRecipeSource'],
    'operations': list['Operation'],
    'description': NotRequired[Union[str, None]],
    'tags': NotRequired[Union[list[str], None]],
    'anchorConceptId': NotRequired[Union[str, None]],
})

PublicDatasetUpdate = TypedDict('PublicDatasetUpdate', {
    'name': NotRequired[str],
    'description': NotRequired[Union[str, None]],
    'sources': NotRequired[list['PublicRecipeSource']],
    'operations': NotRequired[list['Operation']],
    'tags': NotRequired[list[str]],
    'anchorConceptId': NotRequired[Union[str, None]],
})

PublicDatasetUpdateBody = TypedDict('PublicDatasetUpdateBody', {
    'name': NotRequired[str],
    'description': NotRequired[Union[str, None]],
    'sources': NotRequired[list['PublicRecipeSource']],
    'operations': NotRequired[list['Operation']],
    'tags': NotRequired[list[str]],
    'anchorConceptId': NotRequired[Union[str, None]],
})

PublicQuickBuild = TypedDict('PublicQuickBuild', {
    'name': str,
    'spec': 'BuilderSpec',
    'intoDatasetId': NotRequired[Union[str, None]],
})

PublicQuickBuildBody = TypedDict('PublicQuickBuildBody', {
    'name': str,
    'spec': 'BuilderSpec',
    'intoDatasetId': NotRequired[Union[str, None]],
})

PublicQuickBuildPlan = TypedDict('PublicQuickBuildPlan', {
    'spec': 'BuilderSpec',
})

PublicQuickBuildPlanBody = TypedDict('PublicQuickBuildPlanBody', {
    'spec': 'BuilderSpec',
})

PublicRecipeCreate = TypedDict('PublicRecipeCreate', {
    'workspaceId': str,
    'name': str,
    'sources': list['PublicRecipeSource'],
    'operations': list['Operation'],
    'description': NotRequired[Union[str, None]],
    'tags': NotRequired[Union[list[str], None]],
})

PublicRecipeDatasetSource = TypedDict('PublicRecipeDatasetSource', {
    'id': str,
    'name': NotRequired[Union[str, None]],
    'version': NotRequired[Union['FollowPin', None]],
    'type': Literal['DATA_VIEW'],
})

PublicRecipeDefinition = TypedDict('PublicRecipeDefinition', {
    'name': NotRequired[Union[str, None]],
    'description': NotRequired[Union[str, None]],
    'sources': NotRequired[Union[list['PublicRecipeSource'], None]],
    'operations': NotRequired[Union[list['Operation'], None]],
    'tags': NotRequired[Union[list[str], None]],
    'expectedUpdatedAt': NotRequired[Union[str, None]],
})

PublicRecipeDefinitionBody = TypedDict('PublicRecipeDefinitionBody', {
    'name': NotRequired[Union[str, None]],
    'description': NotRequired[Union[str, None]],
    'sources': NotRequired[Union[list['PublicRecipeSource'], None]],
    'operations': NotRequired[Union[list['Operation'], None]],
    'tags': NotRequired[Union[list[str], None]],
    'expectedUpdatedAt': NotRequired[Union[str, None]],
})

PublicRecipeSource = Union['PublicRecipeTableSource', 'PublicRecipeDatasetSource']

PublicRecipeTableSource = TypedDict('PublicRecipeTableSource', {
    'id': str,
    'name': NotRequired[Union[str, None]],
    'version': NotRequired[Union['FollowPin', None]],
    'type': Literal['DATASET'],
    'conceptIds': list[str],
    'conceptVersions': NotRequired[Union[dict[str, Any], None]],
})

QuickBuildDataResponse = TypedDict('QuickBuildDataResponse', {
    'data': 'QuickBuildResponse',
})

QuickBuildPlanResponse = TypedDict('QuickBuildPlanResponse', {
    'data': 'PlanResponse',
})

QuickBuildResponse = TypedDict('QuickBuildResponse', {
    'datasetId': str,
    'name': str,
    'sql': str,
    'grain': str,
    'twinType': NotRequired[Union['DigitalTwinType', None]],
    'rowEstimate': NotRequired[Union[int, None]],
})

RandomPart = TypedDict('RandomPart', {
    'rows': int,
    'seed': str,
    'key': list[str],
    'hash': str,
})

RangeFact = TypedDict('RangeFact', {
    'min': str,
    'max': str,
    'minRow': NotRequired[Union[str, None]],
    'maxRow': NotRequired[Union[str, None]],
})

ReadingColumnSource = Union['ColumnByLabel', 'ColumnByOrdinal']

ReadingColumnType = Literal['text', 'category', 'boolean', 'integer', 'decimal', 'datetime', 'date', 'time', 'duration', 'list', 'json']

ReadingPatch = TypedDict('ReadingPatch', {
    'decode': NotRequired[Union['DecodePatch', None]],
    'region': NotRequired[Union['RegionPatch', None]],
    'layout': NotRequired[Union['Layout', None]],
    'columns': list['ColumnPatch'],
})

RebuildSchedule = TypedDict('RebuildSchedule', {
    'cron': str,
    'timezone': str,
})

RebuildScheduleRequest = TypedDict('RebuildScheduleRequest', {
    'cron': NotRequired[Union[str, None]],
    'frequency': NotRequired[Union[str, None]],
    'timezone': NotRequired[Union[str, None]],
})

Receipt = TypedDict('Receipt', {
    'tableId': str,
    'schemaVersion': str,
    'dataVersion': str,
    'deltaVersion': NotRequired[Union[int, None]],
    'root': NotRequired[Union[str, None]],
    'watermark': NotRequired[Union['Watermark', None]],
    'columns': NotRequired[Union[list[str], None]],
    'keyRange': NotRequired[Union['KeyRange', None]],
    'fingerprint': NotRequired[Union[str, None]],
    'manifest': NotRequired[Union['ReceiptManifest', None]],
    'outputFingerprint': NotRequired[Union[str, None]],
})

ReceiptManifest = TypedDict('ReceiptManifest', {
    'key': str,
    'files': int,
})

RecentPart = TypedDict('RecentPart', {
    'rows': int,
    'by': str,
    'from': str,
    'upTo': str,
})

RecipeChain = TypedDict('RecipeChain', {
    'authored': list[Any],
    'overrides': dict[str, Any],
    'derived': list['DerivedStep'],
    'suggested': NotRequired[list['DerivedStep']],
    'conceptOverrides': NotRequired[Union[dict[str, Any], None]],
    'sources': NotRequired[Union[list[Any], None]],
})

RecipeDeleted = TypedDict('RecipeDeleted', {
    'recipeId': str,
})

RecipeHoldersResponse = TypedDict('RecipeHoldersResponse', {
    'recipeId': str,
    'holders': list['RecipeVersionHolder'],
})

RecipeSettings = TypedDict('RecipeSettings', {
    'followMySources': NotRequired[bool],
    'alwaysMaterialise': NotRequired[bool],
    'neverMaterialise': NotRequired[bool],
    'keepMaterialised': NotRequired[bool],
    'archived': NotRequired[bool],
    'rebuildSchedule': NotRequired[Union['RebuildSchedule', None]],
    'twinProfile': NotRequired[Union['TwinProfile', None]],
    'holdout': NotRequired[Union['HoldoutSetting', None]],
})

RecipeState = TypedDict('RecipeState', {
    'recipeId': str,
    'updatedAt': str,
    'steps': list[Any],
    'prepOverrides': NotRequired[dict[str, Any]],
    'settings': 'RecipeSettings',
    'latestVersionId': NotRequired[Union[str, None]],
})

RecipeVersionHolder = TypedDict('RecipeVersionHolder', {
    'versionId': str,
    'ordinal': int,
    'holder': 'PinHolder',
    'container': NotRequired[Union['HolderContainer', None]],
})

RefusedValue = TypedDict('RefusedValue', {
    'column': NotRequired[Union[str, None]],
    'value': str,
    'row': int,
})

RegionPatch = TypedDict('RegionPatch', {
    'header': NotRequired[Union['HeaderLocator', None]],
    'headerRows': NotRequired[Union[int, None]],
    'skipRows': NotRequired[Union[int, None]],
    'footerRows': NotRequired[Union[int, None]],
    'width': NotRequired[Union['RegionWidth', None]],
    'badRows': NotRequired[Union['BadRows', None]],
    'duplicateNames': NotRequired[Union['DuplicateNames', None]],
    'blankRows': NotRequired[Union['BlankRows', None]],
    'trailingDelimiter': NotRequired[Union['TrailingDelimiter', None]],
    'range': NotRequired[Union[str, None]],
    'dropIndexColumn': NotRequired[Union[bool, None]],
    'workbook': NotRequired[Union['WorkbookRegionPatch', None]],
})

RegionWidth = Literal['header', 'widestRow']

RelationshipRule = TypedDict('RelationshipRule', {
    'ruleType': 'RelationshipRuleType',
    'sourceVariable': str,
    'condition': NotRequired[Union['Condition', None]],
    'conditions': NotRequired[Union[list['Condition'], None]],
    'conditionJoin': NotRequired['ConditionJoin'],
    'allowedValues': NotRequired[Union[list[Union[str, int, float, bool]], None]],
    'minValue': NotRequired[Union[float, None]],
    'maxValue': NotRequired[Union[float, None]],
    'confidence': NotRequired[float],
    'support': NotRequired[int],
    'strength': NotRequired['RuleStrength'],
    'violationRate': NotRequired[Union[float, None]],
    'source': NotRequired['RuleSource'],
    'sourceDatasetId': NotRequired[Union[str, None]],
    'cycle': NotRequired[Union[str, None]],
    'bidirectional': NotRequired[bool],
})

RelationshipRuleType = Literal['conditional_values', 'range', 'set', 'cyclic_active_window', 'cyclic_missing']

RemoteError = TypedDict('RemoteError', {
    'system': str,
    'code': NotRequired[Union[str, None]],
    'message': NotRequired[Union[str, None]],
    'sqlFragment': NotRequired[Union[str, None]],
})

RemoveDuplicatesOperation = TypedDict('RemoveDuplicatesOperation', {
    'type': NotRequired[Literal['REMOVE_DUPLICATES']],
    'column': NotRequired[Union[str, None]],
    'keep': NotRequired['KeepType'],
    'columns': NotRequired[Union[list[str], None]],
})

RenameColumnsOperation = TypedDict('RenameColumnsOperation', {
    'type': NotRequired[Literal['RENAME_COLUMNS']],
    'mapping': dict[str, Any],
})

ReorderStepsRequest = TypedDict('ReorderStepsRequest', {
    'recipeId': str,
    'order': list[str],
})

ReorderStepsRequestBody = TypedDict('ReorderStepsRequestBody', {
    'order': list[str],
})

ReplaceTypeChange = TypedDict('ReplaceTypeChange', {
    'column': str,
    'toType': 'SchemaType',
    'toSubType': NotRequired[Union['SchemaSubType', None]],
    'dateFormat': NotRequired[Union[str, None]],
})

ReplaceTypeOperation = TypedDict('ReplaceTypeOperation', {
    'type': NotRequired[Literal['REPLACE_TYPE']],
    'changes': NotRequired[Union[list['ReplaceTypeChange'], None]],
    'strict': NotRequired[Union[bool, None]],
})

ReplaceValuesOperation = TypedDict('ReplaceValuesOperation', {
    'type': NotRequired[Literal['REPLACE_VALUES']],
    'column': NotRequired[str],
    'mapping': NotRequired[dict[str, Any]],
    'canonical': NotRequired[Union['CanonicalRead', None]],
    'columns': NotRequired[Union[list[str], None]],
    'mode': NotRequired[Union[Literal['mapping', 'nonFiniteToNull', 'canonical'], None]],
})

ReproductionMismatch = TypedDict('ReproductionMismatch', {
    'at': str,
    'expected': 'RowCounts',
    'actual': 'RowCounts',
})

Resolution = Literal['latest', 'previousWhileBuilding', 'proceededStale', 'rebuilt']

ResolveInputRequest = TypedDict('ResolveInputRequest', {
    'recipeId': str,
    'onStale': NotRequired[Union['OnStale', None]],
    'holder': 'PinHolder',
    'factsWaitSeconds': NotRequired[Union[int, None]],
})

ResolveInputRequestBody = TypedDict('ResolveInputRequestBody', {
    'onStale': NotRequired[Union['OnStale', None]],
    'holder': 'PinHolder',
    'factsWaitSeconds': NotRequired[Union[int, None]],
})

ResolveInputResponse = TypedDict('ResolveInputResponse', {
    'recipeVersionId': str,
    'outputFingerprint': str,
    'resolution': 'Resolution',
    'checks': NotRequired[list['TableCheck']],
})

ResolvedInput = TypedDict('ResolvedInput', {
    'datasetId': str,
    'versionId': NotRequired[Union[str, None]],
    'deltaVersion': NotRequired[Union[int, None]],
    'libraryReceipts': NotRequired[list[dict[str, Any]]],
})

RowCounts = TypedDict('RowCounts', {
    'rowCount': int,
    'nullCounts': NotRequired[dict[str, Any]],
})

RowRejectReason = Literal['unseen_category', 'missing_grain_key', 'non_finite', 'column_absent', 'no_neighbour', 'row_dropped_by_prep']

RowRejection = TypedDict('RowRejection', {
    'rowIndex': int,
    'column': str,
    'reason': 'RowRejectReason',
    'value': NotRequired[Any],
    'step': NotRequired[Union['StepRef', None]],
})

RuleSource = Literal['domain', 'statistical', 'schema', 'user', 'calendar']

RuleStrength = Literal['hard', 'soft']

RulesMarker = Literal['measured', 'pending', 'failed']

Rung = Literal['override', 'person', 'derived', 'library', 'detector', 'llm', 'default']

SQLQueryOperation = TypedDict('SQLQueryOperation', {
    'type': NotRequired[Literal['SQL_QUERY']],
    'query': str,
    'columnSourceAliases': NotRequired[Union[dict[str, Any], None]],
    'columnLineage': NotRequired[Union[dict[str, Any], None]],
    'realDivision': NotRequired[bool],
})

SampleOperation = TypedDict('SampleOperation', {
    'type': NotRequired[Literal['SAMPLE']],
    'n': int,
    'seed': NotRequired[int],
})

SampleRecord = TypedDict('SampleRecord', {
    'rows': int,
    'of': int,
    'recent': NotRequired[Union['RecentPart', None]],
    'random': 'RandomPart',
    'method': str,
})

SaveChecked = TypedDict('SaveChecked', {
    'warnings': list[Any],
})

SchemaDiff = TypedDict('SchemaDiff', {
    'added': NotRequired[list[str]],
    'removed': NotRequired[list[str]],
    'typeChanged': NotRequired[list['SchemaTypeChange']],
})

SchemaSubType = Literal['Integer', 'Float', 'UnsignedInteger', 'UnsignedFloat', 'String', 'Number', 'Category', 'Boolean', 'DateTime']

SchemaType = Literal['String', 'Number', 'Boolean', 'DateTime', 'Category', 'Array', 'Unknown', 'None']

SchemaTypeChange = TypedDict('SchemaTypeChange', {
    'field': str,
    'fromType': 'SchemaType',
    'toType': 'SchemaType',
})

SeasonalFact = TypedDict('SeasonalFact', {
    'periods': NotRequired[list['SeasonalPeriod']],
    'rows': int,
    'entities': int,
    'entitiesOf': int,
})

SeasonalPeriod = TypedDict('SeasonalPeriod', {
    'periodSeconds': float,
    'cycleLabel': NotRequired[Union[str, None]],
    'strength': float,
    'confidence': float,
    'amplitude': NotRequired[Union[float, None]],
    'phase': NotRequired[Union[float, None]],
    'order': NotRequired[int],
})

SelectColumnsOperation = TypedDict('SelectColumnsOperation', {
    'type': NotRequired[Literal['SELECT_COLUMNS']],
    'columns': list[str],
})

SentinelFact = TypedDict('SentinelFact', {
    'value': float,
    'count': int,
})

SettingsPatch = TypedDict('SettingsPatch', {
    'recipeId': str,
    'followMySources': NotRequired[Union[bool, None]],
    'alwaysMaterialise': NotRequired[Union[bool, None]],
    'neverMaterialise': NotRequired[Union[bool, None]],
    'keepMaterialised': NotRequired[Union[bool, None]],
    'rebuildSchedule': NotRequired[Union['RebuildScheduleRequest', None]],
    'clearRebuildSchedule': NotRequired[Union[bool, None]],
    'twinProfile': NotRequired[Union['TwinProfile', None]],
    'clearTwinProfile': NotRequired[Union[bool, None]],
    'holdout': NotRequired[Union['HoldoutSetting', None]],
    'clearHoldout': NotRequired[Union[bool, None]],
})

SettingsPatchBody = TypedDict('SettingsPatchBody', {
    'followMySources': NotRequired[Union[bool, None]],
    'alwaysMaterialise': NotRequired[Union[bool, None]],
    'neverMaterialise': NotRequired[Union[bool, None]],
    'keepMaterialised': NotRequired[Union[bool, None]],
    'rebuildSchedule': NotRequired[Union['RebuildScheduleRequest', None]],
    'clearRebuildSchedule': NotRequired[Union[bool, None]],
    'twinProfile': NotRequired[Union['TwinProfile', None]],
    'clearTwinProfile': NotRequired[Union[bool, None]],
    'holdout': NotRequired[Union['HoldoutSetting', None]],
    'clearHoldout': NotRequired[Union[bool, None]],
})

ShapeEnvironments = TypedDict('ShapeEnvironments', {
    'by': list[str],
    'count': NotRequired[Union[int, None]],
})

ShapeSteps = TypedDict('ShapeSteps', {
    'grain': 'BuilderTimeGrain',
    'count': NotRequired[Union[int, None]],
})

SizeDistributionFact = TypedDict('SizeDistributionFact', {
    'empty': int,
    'oneToThree': int,
    'fourToTen': int,
    'elevenToFifty': int,
    'fiftyPlus': int,
    'min': int,
    'max': int,
    'mean': float,
})

SliceResponse = TypedDict('SliceResponse', {
    'outputFingerprint': str,
    'form': 'PreparedForm',
    'reproductionMismatch': NotRequired[Union['ReproductionMismatch', None]],
    'columns': list[str],
    'rows': list[Any],
    'mask': NotRequired[Union[list[dict[str, Any]], None]],
    'observedCounts': NotRequired[Union[dict[str, Any], None]],
    'nextOffset': NotRequired[Union[int, None]],
    'stateId': NotRequired[Union[str, None]],
})

SliceTicket = TypedDict('SliceTicket', {
    'versionId': str,
    'columns': list[str],
    'entityFilter': NotRequired[Union[dict[str, Any], None]],
    'entityComparisonRevision': NotRequired[Union[int, None]],
    'timeRange': NotRequired[Union['TimeRange', None]],
    'limit': NotRequired[Union[int, None]],
    'offset': NotRequired[Union[int, None]],
    'withObserved': NotRequired[Union[bool, None]],
    'outputFingerprint': NotRequired[Union[str, None]],
    'pinned': NotRequired[Union[bool, None]],
    'values': NotRequired[Union[bool, None]],
})

SliceTicketBody = TypedDict('SliceTicketBody', {
    'columns': list[str],
    'entityFilter': NotRequired[Union[dict[str, Any], None]],
    'entityComparisonRevision': NotRequired[Union[int, None]],
    'timeRange': NotRequired[Union['TimeRange', None]],
    'limit': NotRequired[Union[int, None]],
    'offset': NotRequired[Union[int, None]],
    'withObserved': NotRequired[Union[bool, None]],
    'outputFingerprint': NotRequired[Union[str, None]],
    'pinned': NotRequired[Union[bool, None]],
    'values': NotRequired[Union[bool, None]],
})

SortColumn = TypedDict('SortColumn', {
    'column': str,
    'direction': 'SortDirection',
})

SortDirection = Literal['asc', 'desc']

SortOperation = TypedDict('SortOperation', {
    'type': NotRequired[Literal['SORT']],
    'sortColumns': list['SortColumn'],
})

SourceJoinType = Literal['left', 'inner']

SourceProfile = TypedDict('SourceProfile', {
    'source': str,
    'dataVersion': NotRequired[Union[str, None]],
    'rowCount': NotRequired[Union[int, None]],
    'bytes': NotRequired[Union[int, None]],
    'distinct': NotRequired[Union[dict[str, Any], None]],
})

SpecProblem = TypedDict('SpecProblem', {
    'code': str,
    'message': str,
    'fix': NotRequired[Union[str, None]],
    'step': 'PlanStep',
    'conceptId': NotRequired[Union[str, None]],
})

SplitColumnOperation = TypedDict('SplitColumnOperation', {
    'type': NotRequired[Literal['SPLIT_COLUMN']],
    'columnToSplit': str,
    'splitType': 'SplitType',
    'delimiter': NotRequired[Union[str, None]],
    'columns': NotRequired[Union[list['NewColumnDefinition'], None]],
})

SplitFacts = TypedDict('SplitFacts', {
    'rows': int,
    'columns': dict[str, Any],
})

SplitType = Literal['delimiter', 'pattern']

SqlConnectorType = Literal['PostgreSQL', 'MySQL', 'ClickHouse']

StaleCheck = TypedDict('StaleCheck', {
    'versionId': str,
    'notice': NotRequired[Union['StaleNotice', None]],
})

StaleNotice = TypedDict('StaleNotice', {
    'reasons': NotRequired[list['StaleReason']],
    'state': 'StaleState',
    'since': str,
    'checks': NotRequired[Union[list['TableCheck'], None]],
    'why': NotRequired[Union[str, None]],
})

StaleReason = Literal['dataMoved', 'schemaMoved', 'factsMoved', 'recipeMoved']

StaleState = Literal['stale', 'unknown', 'checkNeeded']

StateEvent = Union[Literal['upload', 'sync', 'extraction', 'backfill', 'pin', 'build', 'prepare'], 'OutputRequestEvent']

StateFacts = TypedDict('StateFacts', {
    'key': 'FactsKey',
    'status': 'FactsStatus',
    'notMeasured': NotRequired[Union['NotMeasuredReason', None]],
    'rules': NotRequired[Union['RulesMarker', None]],
    'rows': NotRequired[Union[int, None]],
    'sample': NotRequired[Union['SampleRecord', None]],
    'grain': NotRequired[Union['DetectedGrain', None]],
    'duplicateRows': NotRequired[Union[int, None]],
    'bySplit': NotRequired[Union['FactsBySplit', None]],
    'derivations': NotRequired[Union['DerivationsFact', None]],
    'progress': NotRequired[Union['FactsProgress', None]],
    'error': NotRequired[Union['StructuredError', None]],
    'errorCode': NotRequired[Union[str, None]],
    'errorDetail': NotRequired[Union[str, None]],
    'optionalErrorCode': NotRequired[Union[str, None]],
    'blob': NotRequired[Union[str, None]],
    'digest': NotRequired[Union[str, None]],
    'methodChange': NotRequired[Union['MethodChange', None]],
    'run': NotRequired[Union['FactsRun', None]],
    'queuedAt': NotRequired[Union[str, None]],
})

StateFileKeys = TypedDict('StateFileKeys', {
    'rawKey': NotRequired[Union[str, None]],
    'markdownKey': NotRequired[Union[str, None]],
    'htmlKey': NotRequired[Union[str, None]],
    'extension': NotRequired[Union[str, None]],
})

StateMade = TypedDict('StateMade', {
    'revision': str,
    'workspaceId': str,
    'twinProfile': NotRequired[Union['TwinProfile', None]],
    'preparedFrom': NotRequired[Union[str, None]],
    'preparedBy': NotRequired[Union[str, None]],
})

StateManifest = TypedDict('StateManifest', {
    'root': str,
    'key': str,
    'files': int,
})

StateReadiness = TypedDict('StateReadiness', {
    'ready': bool,
    'waitingOn': NotRequired[list['FactName']],
    'failed': bool,
})

StateRowsRequest = TypedDict('StateRowsRequest', {
    'stateId': str,
    'columns': list[str],
    'offset': NotRequired[Union[int, None]],
    'limit': NotRequired[Union[int, None]],
    'deltaVersion': NotRequired[Union[int, None]],
    'withObserved': NotRequired[Union[bool, None]],
    'tableId': NotRequired[Union[str, None]],
    'newest': NotRequired[Union[bool, None]],
})

StateTree = TypedDict('StateTree', {
    'root': str,
    'leafKey': str,
})

StepCount = TypedDict('StepCount', {
    'stepIndex': int,
    'type': str,
    'column': NotRequired[Union[str, None]],
    'cellsChanged': int,
    'rowsDropped': int,
})

StepOrigin = Union['AuthoredStepOrigin', 'DerivedStepOrigin']

StepRef = TypedDict('StepRef', {
    'stepIndex': int,
    'type': str,
    'reason': NotRequired[Union['DerivedStepReason', None]],
})

StepResult = TypedDict('StepResult', {
    'stepId': str,
    'origin': 'StepOrigin',
    'rowsIn': int,
    'rowsOut': int,
    'columns': list[str],
    'rows': list[Any],
    'truncated': bool,
    'sampled': bool,
    'reason': NotRequired[Union['DerivedStepReason', None]],
})

StoppedOutcome = Literal['failed', 'cancelled']

StringOperator = Union['BooleanOperator', Literal['Contains', 'Does not contain', 'Starts with', 'Ends with']]

StructuredError = TypedDict('StructuredError', {
    'code': str,
    'kind': NotRequired[Union[str, None]],
    'message': str,
    'detail': NotRequired[Union[str, None]],
    'candidates': NotRequired[list['ErrorCandidate']],
    'suggestedFix': NotRequired[Union['SuggestedFix', None]],
    'suggestedQuery': NotRequired[Union[str, None]],
    'retryAfter': NotRequired[Union[float, None]],
    'remote': NotRequired[Union['RemoteError', None]],
    'span': NotRequired[Union[list[Any], None]],
    'schemaChange': NotRequired[Union['SchemaDiff', None]],
    'path': NotRequired[Union[list[Union[str, int]], None]],
    'blockers': NotRequired[Union[list['InUseBlocker'], None]],
    'hidden': NotRequired[Union[int, None]],
    'refused': NotRequired[Union['RefusedValue', None]],
    'operation': NotRequired[Union[str, None]],
    'target': NotRequired[Union[str, None]],
    'runId': NotRequired[Union[str, None]],
})

SuggestedFix = TypedDict('SuggestedFix', {
    'tool': str,
    'args': NotRequired[dict[str, Any]],
})

TableCheck = TypedDict('TableCheck', {
    'tableId': str,
    'status': 'FreshnessStatus',
})

TableColumn = TypedDict('TableColumn', {
    'field': str,
    'type': 'SchemaType',
    'subtype': NotRequired[Union['SchemaSubType', None]],
    'nestedType': NotRequired[Any],
    'physical': NotRequired[Union['PhysicalType', None]],
    'facts': NotRequired[Union['ColumnFacts', None]],
    'originalFormat': NotRequired[Union[str, None]],
    'storedFormat': NotRequired[Union[str, None]],
    'datetimeBasis': NotRequired[Union['DatetimeBasis', None]],
    'displayFormat': NotRequired[Union[str, None]],
    'unit': NotRequired[Union[str, None]],
    'unitModifier': NotRequired[Union[float, None]],
    'dateOrderAssumed': NotRequired[Union[bool, None]],
    'boolean': NotRequired[Union['BooleanRule', None]],
    'description': NotRequired[Union[str, None]],
    'aliases': NotRequired[Union[list[str], None]],
    'categories': NotRequired[Union[list[str], None]],
    'isIndex': NotRequired[Union[bool, None]],
    'availableTypes': NotRequired[Union[list['SchemaType'], None]],
    'displayWidth': NotRequired[Union[int, None]],
    'lineage': NotRequired[Union[list['ColumnSource'], None]],
    'lineageState': NotRequired[Union['ColumnState', None]],
    'definition': NotRequired[Union['ColumnDefinition', None]],
})

TableLayout = TypedDict('TableLayout', {
    'kind': Literal['table'],
})

TableQueryResponse = TypedDict('TableQueryResponse', {
    'columns': list[str],
    'rows': list[Any],
    'pins': list['Receipt'],
    'nextOffset': NotRequired[Union[int, None]],
})

TableSqlQueryRequest = TypedDict('TableSqlQueryRequest', {
    'tableIds': list[str],
    'sql': str,
    'offset': NotRequired[Union[int, None]],
    'limit': NotRequired[Union[int, None]],
    'wallClockSeconds': NotRequired[Union[int, None]],
})

TableStateRecord = TypedDict('TableStateRecord', {
    '_id': str,
    'datasetId': str,
    'tableId': NotRequired[Union[str, None]],
    'schemaVersion': NotRequired[Union[str, None]],
    'organisationId': str,
    'ordinal': int,
    'createdAt': str,
    'createdBy': NotRequired[Union[str, None]],
    'label': NotRequired[Union[str, None]],
    'note': NotRequired[Union[str, None]],
    'event': NotRequired[Union['StateEvent', None]],
    'origin': NotRequired[Union['LegacyStateOrigin', None]],
    'supersedes': NotRequired[Union[str, None]],
    'isTag': NotRequired[Union[bool, None]],
    'autoTagged': NotRequired[Union[bool, None]],
    'storage': NotRequired[Union['StateFileKeys', None]],
    'contentHash': NotRequired[Union[str, None]],
    'sizeBytes': NotRequired[Union[int, None]],
    'pageCount': NotRequired[Union[int, None]],
    'extractionStatus': NotRequired[Union['ExtractionStatus', None]],
    'extractionError': NotRequired[Union['StructuredError', None]],
    'deltaVersion': NotRequired[Union[int, None]],
    'storagePath': NotRequired[Union[str, None]],
    'tree': NotRequired[Union['StateTree', None]],
    'manifest': NotRequired[Union['StateManifest', None]],
    'watermark': NotRequired[Union['Watermark', None]],
    'keyRange': NotRequired[Union['KeyRange', None]],
    'nextRowIndex': NotRequired[Union[int, None]],
    'fingerprint': NotRequired[Union[str, None]],
    'facts': NotRequired[Union['StateFacts', None]],
    'ready': NotRequired[Union['StateReadiness', None]],
    'columns': NotRequired[Union[list['TableColumn'], None]],
    'rowCount': NotRequired[Union[int, None]],
    'bytes': NotRequired[Union[int, None]],
    'importWarnings': NotRequired[Union[list[str], None]],
    'originVersion': NotRequired[Union['OriginVersion', None]],
    'kept': NotRequired[Union[bool, None]],
    'resolvedInputs': NotRequired[Union[list['ResolvedInput'], None]],
    'recipeSnapshot': NotRequired[Union[dict[str, Any], None]],
    'libraryReceipts': NotRequired[list[dict[str, Any]]],
    'inputs': NotRequired[Union[list['Receipt'], None]],
    'made': NotRequired[Union['StateMade', None]],
    'state': NotRequired[Union['VersionState', None]],
    'built': NotRequired[Union['BuiltState', None]],
    'meaning': NotRequired[Union[dict[str, Any], None]],
    'workspaceGrain': NotRequired[Union[dict[str, Any], None]],
})

TimeRange = TypedDict('TimeRange', {
    'from': NotRequired[Union[str, None]],
    'to': NotRequired[Union[str, None]],
})

TimeSeriesAggregateOperation = TypedDict('TimeSeriesAggregateOperation', {
    'type': NotRequired[Literal['TIME_SERIES_AGGREGATE']],
    'timeColumn': str,
    'granularity': 'Granularity',
    'dateFormat': NotRequired[Union[str, None]],
    'aggregations': NotRequired[list['AggregationFunction']],
    'timezone': NotRequired[Union[str, None]],
    'fillEmpty': NotRequired[Union[Literal['none', 'grid'], None]],
    'groupBy': NotRequired[Union[list[str], None]],
    'observedColumn': NotRequired[Union[str, None]],
    'weekOriginMs': NotRequired[Union[int, None]],
})

TimeSeriesJoinOperation = TypedDict('TimeSeriesJoinOperation', {
    'type': NotRequired[Literal['TIME_SERIES_JOIN']],
    'joinType': 'JoinType',
    'leftTimeColumn': str,
    'rightTimeColumn': str,
    'rightSource': str,
    'strategy': 'TimeSeriesJoinStrategy',
    'exactMatchKeys': NotRequired[Union[list['ExactMatchKey'], None]],
    'multiMatch': NotRequired['MultiMatchStrategy'],
    'multiMatchAggregations': NotRequired[Union[list['AggregationFunction'], None]],
    'rightRenames': NotRequired[Union[dict[str, Any], None]],
})

TimeSeriesJoinStrategy = Union['ExactStrategy', 'GranularityStrategy', 'AsOfStrategy', 'IntervalStrategy']

TimeUnit = Literal['minutes', 'hours', 'days']

Tolerance = TypedDict('Tolerance', {
    'value': float,
    'unit': 'ToleranceUnit',
})

ToleranceUnit = Literal['us', 'ms', 's', 'm', 'h', 'd']

TraceRequest = TypedDict('TraceRequest', {
    'versionId': str,
    'columns': NotRequired[Union[list[str], None]],
    'entityFilter': NotRequired[Union[dict[str, Any], None]],
    'timeRange': NotRequired[Union['TimeRange', None]],
    'limit': NotRequired[Union[int, None]],
    'offset': NotRequired[Union[int, None]],
})

TraceRequestBody = TypedDict('TraceRequestBody', {
    'columns': NotRequired[Union[list[str], None]],
    'entityFilter': NotRequired[Union[dict[str, Any], None]],
    'timeRange': NotRequired[Union['TimeRange', None]],
    'limit': NotRequired[Union[int, None]],
    'offset': NotRequired[Union[int, None]],
})

TraceResponse = TypedDict('TraceResponse', {
    'outputFingerprint': str,
    'changes': list['CellChange'],
    'truncated': bool,
})

TrailingDelimiter = Literal['drop']

TrailingText = Literal['refuse', 'ignore']

TransposeAsOfStrategy = TypedDict('TransposeAsOfStrategy', {
    'type': NotRequired[Literal['asOf']],
    'direction': 'AsOfDirection',
    'tolerance': NotRequired[Union['Tolerance', None]],
    'referenceEnvironment': NotRequired[Union[dict[str, Any], None]],
})

TransposeExactStrategy = TypedDict('TransposeExactStrategy', {
    'type': NotRequired[Literal['exact']],
})

TransposeGranularityStrategy = TypedDict('TransposeGranularityStrategy', {
    'type': NotRequired[Literal['granularity']],
    'granularity': 'Granularity',
})

TransposeOperation = TypedDict('TransposeOperation', {
    'type': NotRequired[Literal['TRANSPOSE']],
    'timeColumn': str,
    'envColumns': list[str],
    'valueColumns': list[str],
    'columnTemplate': str,
    'joinStrategy': NotRequired[Union['TransposeOperationJoinStrategy', None]],
})

TransposeOperationJoinStrategy = Union['TransposeExactStrategy', 'TransposeGranularityStrategy', 'TransposeAsOfStrategy']

TrendFact = TypedDict('TrendFact', {
    'slopePerSecond': float,
    'r2': float,
    'rows': int,
})

TwinProfile = Literal['static', 'temporal', 'panel_temporal', 'panel_static', 'equation_discovery', 'causal_discovery_static', 'causal_discovery_temporal']

TypeFact = TypedDict('TypeFact', {
    'logical': 'SchemaType',
    'stored': str,
    'unread': int,
})

UnavailableGrain = TypedDict('UnavailableGrain', {
    'grain': str,
    'reason': str,
})

UnmatchedRuleType = Literal['error', 'drop', 'append']

UnpivotLayout = TypedDict('UnpivotLayout', {
    'kind': Literal['unpivot'],
    'labelHeader': NotRequired[Union[str, None]],
    'unpivotLabels': list[str],
})

ValueClass = Literal['continuous', 'sparse_event', 'bursty', 'binary_indicator']

ValueCount = TypedDict('ValueCount', {
    'value': str,
    'count': int,
})

VersionDigests = TypedDict('VersionDigests', {
    'sources': str,
    'facts': str,
    'recipe': str,
})

VersionFollowMode = Literal['followLatest', 'stayOn']

VersionNotify = TypedDict('VersionNotify', {
    'webhookUrl': str,
})

VersionPage = TypedDict('VersionPage', {
    'items': list['TableStateRecord'],
    'nextCursor': NotRequired[Union[str, None]],
})

VersionProfile = TypedDict('VersionProfile', {
    'sampled': NotRequired[bool],
    'sampleRows': NotRequired[Union[int, None]],
    'sources': NotRequired[list['SourceProfile']],
})

VersionState = Literal['building', 'complete']

VersionTrigger = Literal['manual', 'rebuild', 'automatic', 'training', 'train', 'schedule', 'ontologyPassLanded']

VersionWarning = TypedDict('VersionWarning', {
    'kind': 'VersionWarningKind',
    'column': str,
    'message': str,
    'sources': NotRequired[list['ColumnSource']],
    'joinKey': NotRequired[Union[list[str], None]],
    'scopedKey': NotRequired[Union[list[str], None]],
})

VersionWarningKind = Literal['joinedColumnClash', 'ontologyPassPending', 'joinMultipliesRows']

Watermark = TypedDict('Watermark', {
    'column': str,
    'value': str,
    'rowCount': NotRequired[Union[int, None]],
    'relationRows': NotRequired[Union[int, None]],
})

WindowOperation = TypedDict('WindowOperation', {
    'type': NotRequired[Literal['WINDOW']],
    'function': Literal['rowNumber', 'rank', 'denseRank', 'lag', 'lead', 'cumSum', 'rollingSum', 'rollingAvg', 'rollingMin', 'rollingMax'],
    'column': NotRequired[Union[str, None]],
    'size': NotRequired[Union[int, None]],
    'partitionBy': NotRequired[list[str]],
    'orderBy': NotRequired[list['SortColumn']],
    'outputColumn': str,
})

WorkbookDecodePatch = TypedDict('WorkbookDecodePatch', {
    'kind': Literal['workbook'],
    'sheets': NotRequired[Union[list[str], None]],
    'stacked': NotRequired[Union[bool, None]],
    'includeHidden': NotRequired[Union[bool, None]],
})

WorkbookRegionPatch = TypedDict('WorkbookRegionPatch', {
    'rangeHint': NotRequired[Union[str, None]],
    'dropFlagged': NotRequired[Union[bool, None]],
    'nextLabels': NotRequired[Union[list[str], None]],
    'requiredLabels': NotRequired[Union[list[str], None]],
    'numericLabels': NotRequired[Union[list[str], None]],
    'excludeLabels': NotRequired[Union[list[str], None]],
})

WriteMode = Literal['append', 'merge']

ZerosFact = TypedDict('ZerosFact', {
    'zeros': int,
    'values': int,
    'zeroRunP95': NotRequired[Union[int, None]],
    'otherRunP95': NotRequired[Union[int, None]],
})
