# Generated from contracts/src through contracts/dist/openapi.json. Do not edit.
"""Ontology wire types; regenerate with scripts/generate_ontology_contracts.py."""
from typing import Any, Literal, TypedDict, Union
from typing_extensions import NotRequired

ActorKind = Literal['user', 'agent']

AnchorConceptClassification = Union[Literal['identifier', 'location'], 'GrainAxis']

AnchorContract = TypedDict('AnchorContract', {
    'entity': NotRequired[Union['AnchorContractEntry', None]],
    'time': NotRequired[Union['AnchorContractEntry', None]],
    'location': NotRequired[Union['AnchorContractEntry', None]],
})

AnchorContractEntry = TypedDict('AnchorContractEntry', {
    'conceptRef': str,
    'canon': NotRequired[Union[str, None]],
    'granularity': NotRequired[Union[str, None]],
    'coverageStart': NotRequired[Union[str, None]],
    'coverageEnd': NotRequired[Union[str, None]],
    'cardinality': NotRequired[Union[int, None]],
})

AnchorMergeProposal = TypedDict('AnchorMergeProposal', {
    'targetConceptId': str,
    'sourceConceptIds': list[str],
})

ApplyConflict = TypedDict('ApplyConflict', {
    'conceptId': str,
    'field': str,
    'value': Any,
    'message': str,
})

ApplyRefusal = TypedDict('ApplyRefusal', {
    'command': int,
    'factId': NotRequired[Union[str, None]],
    'code': str,
    'reason': str,
})

ApplyResult = TypedDict('ApplyResult', {
    'diff': NotRequired[dict[str, Any]],
    'createdConceptIds': NotRequired[list[str]],
    'factIds': NotRequired[list[str]],
    'formulaParentFactIds': NotRequired[list[str]],
    'enrichmentFactIds': NotRequired[list[str]],
    'proposalsTouched': NotRequired[list[str]],
    'sweptReferences': NotRequired[list['SweptReference']],
    'refusals': NotRequired[list['ApplyRefusal']],
    'conflicts': NotRequired[list['ApplyConflict']],
    'setAside': NotRequired[list['Fact']],
    'setAsideViewLinks': NotRequired[list[str]],
    'ontologyVersion': int,
    'dryRun': NotRequired[bool],
})

AssertCommand = TypedDict('AssertCommand', {
    'op': Literal['assert'],
    'subject': 'FactSubject',
    'field': 'FactField',
    'value': NotRequired[Any],
    'evidence': NotRequired[Union[dict[str, Any], None]],
})

Axis = Literal['time', 'entity', 'point']

BadRows = Literal['quarantine', 'pad', 'refuse']

BindingProposal = TypedDict('BindingProposal', {
    'conceptId': str,
    'datasetId': str,
    'field': str,
    'valueMap': NotRequired[Union[dict[str, Any], None]],
})

BindingRef = TypedDict('BindingRef', {
    'datasetId': str,
    'column': str,
})

BindingSource = Literal['ingest', 'statistical', 'llm', 'user', 'install']

BindingStatus = Literal['confirmed', 'suggested']

BindingSubject = TypedDict('BindingSubject', {
    'kind': Literal['binding'],
    'datasetId': str,
    'column': str,
})

BlankRows = Literal['skip']

BooleanBlank = Literal['false', 'null']

BooleanRule = TypedDict('BooleanRule', {
    'true': list[str],
    'false': list[str],
    'blank': 'BooleanBlank',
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

CanonicalRead = TypedDict('CanonicalRead', {
    'valueMap': NotRequired[Union[dict[str, Any], None]],
    'placeType': NotRequired[Union['LocationType', None]],
    'vocabulary': NotRequired[Union[str, None]],
    'gazetteer': NotRequired[Union['GazetteerRead', None]],
    'knownValues': NotRequired[Union[list[str], None]],
    'closed': NotRequired[Union[bool, None]],
    'text': NotRequired[Union[bool, None]],
})

CatalogBinding = TypedDict('CatalogBinding', {
    'datasetId': str,
    'field': str,
    'status': NotRequired['BindingStatus'],
    'keyRole': NotRequired[Union['KeyRole', None]],
    'confidence': NotRequired[Union[float, None]],
    'verdict': NotRequired[Union['ConformanceVerdict', None]],
})

CatalogDataset = TypedDict('CatalogDataset', {
    'datasetId': str,
    'name': str,
})

CatalogSort = Literal['name', 'schemaType', 'conceptClassification', 'updatedAt', 'bindingCount']

CatalogTag = TypedDict('CatalogTag', {
    'tag': str,
    'count': int,
})

CategoricalSeasonalPeriod = TypedDict('CategoricalSeasonalPeriod', {
    'periodSeconds': float,
    'cycleLabel': NotRequired[Union[str, None]],
    'nPhaseBins': int,
    'cramersV': float,
    'chi2PerDof': NotRequired[Union[float, None]],
    'phaseDistribution': NotRequired[Union[list[list[float]], None]],
    'levels': NotRequired[Union[list[str], None]],
})

CellOutcomeKind = Literal['unreadable', 'refused']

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

ColumnPatch = TypedDict('ColumnPatch', {
    'match': 'ColumnMatch',
    'set': 'ColumnSpecPatch',
    'drop': NotRequired[Union[bool, None]],
})

ColumnRole = Literal['time', 'entity', 'feature', 'target', 'working']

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

CompositeIdentityBinding = TypedDict('CompositeIdentityBinding', {
    'datasetId': str,
    'idField': str,
    'scopeField': NotRequired[Union[str, None]],
})

CompositeIdentityProposal = TypedDict('CompositeIdentityProposal', {
    'conceptId': str,
    'scopeConceptId': str,
    'idFieldName': str,
    'scopeFieldName': str,
    'canonicalDatasetId': str,
    'rows': int,
    'collisions': int,
    'compositeRatio': float,
    'bindings': NotRequired[list['CompositeIdentityBinding']],
})

Compression = Literal['none', 'gzip']

ConceptDetail = TypedDict('ConceptDetail', {
    'ontologyVersion': int,
    'concept': 'OntologyConcept',
    'resolvedMetadata': 'ConceptMetadata',
    'provenance': NotRequired[dict[str, Any]],
    'competingFacts': NotRequired[list['Fact']],
    'proposals': NotRequired[list['OntologySuggestion']],
    'usages': NotRequired[list['ConceptUsage']],
    'datasets': NotRequired[list['CatalogDataset']],
    'fillOptions': NotRequired[dict[str, Any]],
})

ConceptKind = Literal['standard', 'derived', 'metric']

ConceptMetadata = TypedDict('ConceptMetadata', {
    'dateTimeFormat': NotRequired[Union[str, None]],
    'displayFormat': NotRequired[Union[str, None]],
    'categories': NotRequired[Union[list[str], None]],
    'minValue': NotRequired[Union[float, None]],
    'maxValue': NotRequired[Union[float, None]],
    'isMonotonicallyIncreasing': NotRequired[Union[bool, None]],
    'isMonotonicallyDecreasing': NotRequired[Union[bool, None]],
    'averageInterval': NotRequired[Union[float, None]],
    'isConsistentInterval': NotRequired[Union[bool, None]],
    'isUnique': NotRequired[Union[bool, None]],
    'isCyclic': NotRequired[Union[bool, None]],
    'isHeterogeneousIdentifier': NotRequired[Union[bool, None]],
    'compositeScopeConceptId': NotRequired[Union[str, None]],
    'isUniformDistribution': NotRequired[Union[bool, None]],
    'nanFillStrategy': NotRequired[Union['NanFillStrategy', None]],
    'fillValue': NotRequired[Union[float, str, bool, None]],
    'measureKind': NotRequired[Union['MeasureKind', None]],
    'isSeasonal': NotRequired[Union[bool, None]],
    'changeRate': NotRequired[Union[float, None]],
    'unit': NotRequired[Union[str, None]],
    'unitModifier': NotRequired[Union[float, None]],
    'higherIsBetter': NotRequired[Union[bool, None]],
    'elementSchemaType': NotRequired[Union['SchemaType', None]],
    'elementCategories': NotRequired[Union[list[str], None]],
    'sizeStatistics': NotRequired[Union[dict[str, Any], None]],
    'isEqualInterval': NotRequired[Union[bool, None]],
    'intervalSize': NotRequired[Union[float, None]],
    'valueClass': NotRequired[Union['ValueClass', None]],
    'fracZero': NotRequired[Union[float, None]],
    'zeroRunLengthP95': NotRequired[Union[int, None]],
    'nonZeroRunLengthP95': NotRequired[Union[int, None]],
    'trendSlopePerSecond': NotRequired[Union[float, None]],
    'trendR2': NotRequired[Union[float, None]],
    'emailFraction': NotRequired[Union[float, None]],
    'wordsFraction': NotRequired[Union[float, None]],
    'medianLength': NotRequired[Union[float, None]],
    'distinctLengthCount': NotRequired[Union[int, None]],
    'locationType': NotRequired[Union['LocationType', None]],
    'coordinateFormat': NotRequired[Union['CoordinateFormat', None]],
    'locationDetectionSource': NotRequired[Union['LocationDetectionSource', None]],
    'coordinatePairConceptId': NotRequired[Union[str, None]],
    'coordinateDatum': NotRequired[Union['CoordinateDatum', None]],
    'latitudeInRangeFraction': NotRequired[Union[float, None]],
    'longitudeInRangeFraction': NotRequired[Union[float, None]],
    'fractionalPartFraction': NotRequired[Union[float, None]],
    'coordinatePairFraction': NotRequired[Union[float, None]],
    'dmsCoordinateFraction': NotRequired[Union[float, None]],
    'postalCodeFraction': NotRequired[Union[float, None]],
    'addressShapeFraction': NotRequired[Union[float, None]],
    'digitFraction': NotRequired[Union[float, None]],
    'enrichments': NotRequired[dict[str, Any]],
    'tsGranularity': NotRequired[Union[str, None]],
    'tsValidGranularities': NotRequired[Union[list[str], None]],
    'tsTypicalDeltaSeconds': NotRequired[Union[float, None]],
    'tsSelectedGrid': NotRequired[Union[str, None]],
    'tsGapProfile': NotRequired[Union['GapProfile', None]],
    'tsSeasonalPeriods': NotRequired[Union[list['SeasonalPeriod'], None]],
    'tsCategoricalSeasonality': NotRequired[Union[list['CategoricalSeasonalPeriod'], None]],
    'tsMissingPatterns': NotRequired[Union[list['CyclicPattern'], None]],
    'tsActiveWindows': NotRequired[Union[list['CyclicPattern'], None]],
    'tsRecordingCalendar': NotRequired[Union[list['CyclicPattern'], None]],
    'tsDutyCycles': NotRequired[Union[list['CyclicPattern'], None]],
    'tsSeasonalWindows': NotRequired[Union[list['CyclicPattern'], None]],
    'tsAnalyzerVersion': NotRequired[Union[str, None]],
    'tsAnalyzedAt': NotRequired[Union[str, None]],
})

ConceptSubject = TypedDict('ConceptSubject', {
    'kind': Literal['concept'],
    'conceptId': str,
})

ConceptUsage = TypedDict('ConceptUsage', {
    'kind': 'ConceptUsageKind',
    'id': str,
    'name': str,
    'via': NotRequired[Union[str, None]],
})

ConceptUsageKind = Literal['dataset', 'dataView', 'concept', 'metric']

ConceptValueMapping = TypedDict('ConceptValueMapping', {
    'canonicalValue': str,
    'aliases': NotRequired[list[str]],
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

ConditionalRuleProposal = TypedDict('ConditionalRuleProposal', {
    'targetConceptId': str,
    'sourceField': str,
    'targetField': str,
    'sourceValues': list[str],
    'allowedValues': list[str],
    'support': int,
    'violationRate': float,
})

ConditionalsFact = TypedDict('ConditionalsFact', {
    'rules': list['RelationshipRule'],
    'candidates': list['ConditionalCandidate'],
})

ConformanceReport = TypedDict('ConformanceReport', {
    'rowsScanned': int,
    'nullRate': float,
    'allowedValueCoverage': NotRequired[Union[float, None]],
    'unresolvedValues': NotRequired[list['UnresolvedValue']],
    'inferredGranularity': NotRequired[Union[str, None]],
    'granularityMatch': NotRequired[Union[bool, None]],
    'duplicateAnchorKeys': NotRequired[Union[int, None]],
    'unitNote': NotRequired[Union[str, None]],
    'verdict': NotRequired['ConformanceVerdict'],
})

ConformanceVerdict = Literal['pass', 'warn', 'fail']

ConnectorSource = TypedDict('ConnectorSource', {
    'kind': Literal['connector'],
    'connectorId': str,
})

ConnectorWriteMode = Union['WriteMode', Literal['replace']]

CoordinateDatum = Literal['wgs84', 'gcj02', 'bd09']

CoordinateFormat = Literal['dd', 'dms', 'ddm']

CreateCommand = TypedDict('CreateCommand', {
    'op': Literal['create'],
    'concept': 'NewConcept',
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

DatasetFieldMapping = TypedDict('DatasetFieldMapping', {
    'datasetId': str,
    'field': str,
    'status': NotRequired['BindingStatus'],
    'source': NotRequired['BindingSource'],
    'confidence': NotRequired[Union[float, None]],
    'evidence': NotRequired[Union[str, None]],
    'valueMap': NotRequired[Union[dict[str, Any], None]],
    'scopeFields': NotRequired[Union[list[str], None]],
    'precedence': NotRequired[Union[int, None]],
    'keyRole': NotRequired[Union['KeyRole', None]],
    'referenceGroup': NotRequired[Union[str, None]],
    'referenceRole': NotRequired[Union['ReferenceRole', None]],
    'referenceComparedRows': NotRequired[Union[int, None]],
    'referenceDisagreedRows': NotRequired[Union[int, None]],
    'inGrain': NotRequired[Union[bool, None]],
    'grainShape': NotRequired[Union['GrainShape', None]],
    'edgeEnd': NotRequired[Union['EdgeEnd', None]],
    'edgeDirected': NotRequired[Union[bool, None]],
    'edgePartner': NotRequired[Union[str, None]],
    'conformance': NotRequired[Union['ConformanceReport', None]],
    'decidedBy': NotRequired[Union[str, None]],
    'decidedAt': NotRequired[Union[str, None]],
})

DatetimeBasis = Literal['local', 'instant']

DatetimeRule = TypedDict('DatetimeRule', {
    'formats': list[str],
    'dayFirst': NotRequired[Union[bool, None]],
    'serial': NotRequired[Union['DatetimeSerial', None]],
    'combineWith': NotRequired[Union[str, None]],
})

DatetimeSerial = Literal['excel1900']

DecideCommand = TypedDict('DecideCommand', {
    'op': Literal['decide'],
    'factIds': list[str],
    'verdict': 'DecideVerdict',
    'allowNonconforming': NotRequired[bool],
})

DecideVerdict = Literal['accept', 'reject']

DecimalMark = Literal['.', ',']

DecodePatch = Union['DelimitedDecodePatch', 'WorkbookDecodePatch', 'JsonDecodePatch', 'ParquetDecodePatch', 'DocumentTableDecodePatch']

DeleteCommand = TypedDict('DeleteCommand', {
    'op': Literal['delete'],
    'concept': str,
    'force': NotRequired[bool],
})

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

DerivationKind = Literal['op', 'formula', 'detected', 'join']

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

DerivedConceptInfo = TypedDict('DerivedConceptInfo', {
    'kind': NotRequired[Union['DerivationKind', None]],
    'formula': NotRequired[Union[str, None]],
    'formulaBlocks': NotRequired[Union['ScalarFormulaNode', None]],
    'derivedType': NotRequired['DerivedType'],
    'source': NotRequired[Union['DerivedSource', None]],
    'sourceColumns': NotRequired[list[str]],
    'expression': NotRequired[Union[str, None]],
    'r2': NotRequired[Union[float, None]],
    'isDeterministic': NotRequired[Union[bool, None]],
    'lag': NotRequired[Union[int, None]],
    'cumulativeDirection': NotRequired[Union[str, None]],
    'sourceDataViewId': NotRequired[Union[str, None]],
    'operationLineage': NotRequired[Union['OperationLineage', None]],
    'viewSnapshot': NotRequired[Union['ViewSnapshot', None]],
    'lineageHash': NotRequired[Union[str, None]],
    'sourceJoinConfig': NotRequired[Union['SourceJoinConfig', None]],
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

DerivedIdentityProposal = TypedDict('DerivedIdentityProposal', {
    'datasetId': str,
    'columns': list[str],
    'whole': str,
    'parts': list[str],
    'form': 'IdentityForm',
    'expression': str,
    'conceptId': str,
    'cofiniteRows': int,
    'exactRows': int,
})

DerivedSource = Literal['user', 'detected', 'discovered']

DerivedType = Literal['manual', 'datetime_component', 'lag', 'cumulative', 'step_change', 'algebraic_identity', 'complement', 'ratio', 'view_operation', 'array_component']

DetectedConceptStructure = TypedDict('DetectedConceptStructure', {
    'temporalPrerequisites': NotRequired[list[str]],
    'suggestedRole': NotRequired[Union['SuggestedRole', None]],
})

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

DetectorSource = TypedDict('DetectorSource', {
    'kind': Literal['detector'],
    'name': str,
    'version': str,
})

DigitGrouping = Union['DecimalMark', Literal[' ', "'", 'none']]

DistinctFact = TypedDict('DistinctFact', {
    'count': int,
    'exact': bool,
    'relativeError': NotRequired[Union[float, None]],
})

DocumentTableDecodePatch = TypedDict('DocumentTableDecodePatch', {
    'kind': Literal['documentTable'],
    'tableIndex': NotRequired[Union[int, None]],
})

DuplicateNames = Literal['suffix']

EdgeAttribute = TypedDict('EdgeAttribute', {
    'column': str,
    'conceptId': NotRequired[Union[str, None]],
    'unit': NotRequired[Union[str, None]],
})

EdgeEnd = Literal['from', 'to']

EncodingId = Literal['utf-8', 'utf-8-sig', 'utf-16le', 'utf-16be', 'windows-1252', 'iso-8859-1', 'iso-8859-15', 'shift_jis', 'euc-jp', 'gb18030', 'big5', 'euc-kr', 'windows-1250', 'windows-1251', 'koi8-r', 'macintosh', 'cp437', 'cp950', 'utf-32le', 'utf-32be']

EntityBinding = TypedDict('EntityBinding', {
    'param': str,
    'location': NotRequired[Literal['query', 'path']],
    'canon': NotRequired[Literal['as-is', 'upper', 'lower']],
    'listStyle': NotRequired[Literal['csv', 'repeat', 'none']],
    'perRequest': NotRequired[int],
    'sampleValues': NotRequired[list[str]],
})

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

ExclusionProposal = TypedDict('ExclusionProposal', {
    'datasetId': str,
    'field': str,
    'reason': str,
})

Fact = TypedDict('Fact', {
    '_id': str,
    'workspaceId': str,
    'subject': 'FactSubject',
    'subjectKey': str,
    'field': 'FactField',
    'key': NotRequired[Union[str, None]],
    'value': NotRequired[Any],
    'source': 'FactSource',
    'status': 'FactStatus',
    'evidence': NotRequired[Union[dict[str, Any], None]],
    'actor': str,
    'surface': 'FactSurface',
    'cause': NotRequired[Union[str, None]],
    'supersedes': NotRequired[Union[str, None]],
    'stood': NotRequired[Union['FactStatus', None]],
    'at': str,
    'ontologyVersion': NotRequired[int],
})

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

FactField = Literal['name', 'description', 'conceptClassification', 'schemaType', 'schemaSubtype', 'conceptKind', 'metricSql', 'derivation', 'role', 'rule', 'tag', 'valueMapping', 'anchorLink', 'temporalPrerequisite', 'trustTier', 'exclusion', 'binding', 'keyRole', 'referenceGroup', 'referenceRole', 'inGrain', 'grainShape', 'edgeEnd', 'edgeDirected', 'edgePartner', 'valueMap', 'canonicalField', 'scopeFields', 'precedence', 'dateTimeFormat', 'displayFormat', 'categories', 'minValue', 'maxValue', 'isMonotonicallyIncreasing', 'isMonotonicallyDecreasing', 'averageInterval', 'isConsistentInterval', 'isUnique', 'isCyclic', 'isHeterogeneousIdentifier', 'compositeScopeConceptId', 'isUniformDistribution', 'nanFillStrategy', 'fillValue', 'measureKind', 'isSeasonal', 'changeRate', 'unit', 'unitModifier', 'higherIsBetter', 'elementSchemaType', 'elementCategories', 'sizeStatistics', 'isEqualInterval', 'intervalSize', 'valueClass', 'fracZero', 'zeroRunLengthP95', 'nonZeroRunLengthP95', 'trendSlopePerSecond', 'trendR2', 'emailFraction', 'wordsFraction', 'medianLength', 'distinctLengthCount', 'locationType', 'coordinateFormat', 'locationDetectionSource', 'coordinatePairConceptId', 'coordinateDatum', 'latitudeInRangeFraction', 'longitudeInRangeFraction', 'fractionalPartFraction', 'coordinatePairFraction', 'dmsCoordinateFraction', 'postalCodeFraction', 'addressShapeFraction', 'digitFraction', 'enrichments', 'tsGranularity', 'tsValidGranularities', 'tsTypicalDeltaSeconds', 'tsSelectedGrid', 'tsGapProfile', 'tsSeasonalPeriods', 'tsCategoricalSeasonality', 'tsMissingPatterns', 'tsActiveWindows', 'tsRecordingCalendar', 'tsDutyCycles', 'tsSeasonalWindows', 'tsPerEnvProfiles', 'tsAnalyzerVersion', 'tsAnalyzedAt', 'mergeInto', 'replicaOf', 'lineageDrift', 'consolidationQuarantined', 'conformance', 'columnStats', 'existence', 'layer']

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

FactSource = Union['PersonSource', 'LibrarySource', 'ConnectorSource', 'DetectorSource', 'LlmSource']

FactStatus = Literal['asserted', 'proposed', 'rejected', 'retracted', 'superseded']

FactSubject = Union['ConceptSubject', 'BindingSubject']

FactSurface = Union['OverrideSurface', Literal['pipeline']]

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

FoundationalOntologyKind = Literal['grounded', 'contractOnly']

FoundationalOntologyManifest = TypedDict('FoundationalOntologyManifest', {
    'ontologyId': str,
    'name': str,
    'description': NotRequired[Union[str, None]],
    'domain': NotRequired[Union[str, None]],
    'version': str,
    'publisherOrgId': str,
    'sourceWorkspaceId': NotRequired[str],
    'publishedAt': NotRequired[str],
    'publishedBy': NotRequired[Union[str, None]],
    'trustTier': NotRequired['TrustTier'],
    'kind': NotRequired['FoundationalOntologyKind'],
    'anchorContract': NotRequired['AnchorContract'],
    'provenance': NotRequired[list['ProvenanceSource']],
    'datasets': NotRequired[dict[str, Any]],
    'conceptCount': NotRequired[int],
})

Fractional = Union[Literal['keepDecimal', 'round'], 'Overrun']

Freshness = TypedDict('Freshness', {
    'latency': NotRequired[str],
    'revisableWindow': NotRequired[str],
    'coverageStart': NotRequired[Union[str, None]],
})

FreshnessStatus = Literal['fresh', 'stale', 'unknown']

GapFact = TypedDict('GapFact', {
    'calendarAdjusted': NotRequired[bool],
    'rawGapCount': NotRequired[Union[int, None]],
    'expectedIntervalSeconds': NotRequired[Union[float, None]],
    'p50GapSeconds': NotRequired[Union[float, None]],
    'p95GapSeconds': NotRequired[Union[float, None]],
    'p99GapSeconds': NotRequired[Union[float, None]],
    'maxGapSeconds': NotRequired[Union[float, None]],
    'gapCount': NotRequired[Union[int, None]],
    'largestGapStart': NotRequired[Union[str, None]],
    'granularity': NotRequired[Union[str, None]],
    'validGranularities': NotRequired[Union[list[str], None]],
})

GapProfile = TypedDict('GapProfile', {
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

GeoPoint = TypedDict('GeoPoint', {
    'lat': float,
    'lon': float,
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

GrainAxis = Literal['time', 'location']

GrainHints = TypedDict('GrainHints', {
    'time': NotRequired[list[str]],
    'entity': NotRequired[list[str]],
})

GrainShape = Literal['panel', 'series', 'event_log', 'cross_section']

GraphAssociation = TypedDict('GraphAssociation', {
    'id': str,
    'conceptId': str,
    'name': str,
    'formula': NotRequired[Union[str, None]],
    'between': list[str],
    'via': NotRequired[Union[str, None]],
})

GraphClass = TypedDict('GraphClass', {
    'id': str,
    'datasetId': str,
    'name': str,
    'sourceLabel': str,
    'sizeLabel': str,
    'status': 'GraphClassStatus',
    'pendingCount': NotRequired[int],
    'reference': NotRequired[Union['GraphReferenceMark', None]],
    'onDemand': NotRequired[Union['GraphOnDemandMark', None]],
    'keys': list['GraphKeyRow'],
    'concepts': list['GraphConceptRow'],
    'computed': list['GraphComputedRow'],
    'grain': NotRequired[Union['GraphGrain', None]],
})

GraphClassStatus = Literal['ready', 'attention']

GraphComputedRow = TypedDict('GraphComputedRow', {
    'conceptId': str,
    'name': str,
    'formula': NotRequired[Union[str, None]],
})

GraphConceptRow = TypedDict('GraphConceptRow', {
    'conceptId': str,
    'name': str,
    'field': str,
    'schemaType': str,
    'library': NotRequired[bool],
    'unit': NotRequired[Union[str, None]],
    'pending': NotRequired[bool],
})

GraphEdge = TypedDict('GraphEdge', {
    'id': str,
    'kind': 'AnchorConceptClassification',
    'library': NotRequired[bool],
    'source': str,
    'target': str,
    'sourceRow': str,
    'targetRow': str,
    'label': str,
    'conceptId': str,
    'cardinality': 'GraphEdgeCardinality',
    'unplanned': NotRequired[bool],
    'plannedWith': NotRequired[Union[list[str], None]],
})

GraphEdgeCardinality = Literal['unique', 'repeats', 'plain']

GraphGrain = TypedDict('GraphGrain', {
    'entities': list[str],
    'time': NotRequired[Union[str, None]],
    'shape': NotRequired[Union['GrainShape', None]],
    'timeAnchor': NotRequired[Union[str, None]],
})

GraphHub = TypedDict('GraphHub', {
    'id': str,
    'conceptId': str,
    'kind': 'AnchorConceptClassification',
    'name': str,
    'datasetIds': list[str],
})

GraphKeyRole = Literal['unique', 'ref']

GraphKeyRow = TypedDict('GraphKeyRow', {
    'conceptId': str,
    'name': str,
    'field': str,
    'kind': 'AnchorConceptClassification',
    'role': NotRequired[Union['GraphKeyRole', None]],
    'multiplicity': NotRequired[Union['GraphEdgeCardinality', None]],
    'detail': NotRequired[Union[str, None]],
    'pending': NotRequired[bool],
    'library': NotRequired[bool],
    'grain': NotRequired[bool],
    'timeAnchor': NotRequired[bool],
})

GraphMetric = TypedDict('GraphMetric', {
    'conceptId': str,
    'name': str,
    'unit': NotRequired[Union[str, None]],
    'datasetIds': list[str],
    'datasetNames': list[str],
})

GraphOnDemandMark = TypedDict('GraphOnDemandMark', {
    'from': NotRequired[Union[str, None]],
    'to': str,
})

GraphReferenceMark = TypedDict('GraphReferenceMark', {
    'ontologyId': str,
    'version': str,
    'trustTier': NotRequired[Union['TrustTier', None]],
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

IdentifierClassificationProposal = TypedDict('IdentifierClassificationProposal', {
    'conceptId': str,
    'field': str,
    'distinctCount': int,
    'cardinality': float,
})

IdentityForm = Literal['sum', 'product', 'ratio']

IdentityOperator = Literal['multiply', 'subtract', 'divide']

InUseBlocker = TypedDict('InUseBlocker', {
    'id': str,
    'name': str,
})

InstallAnchorFilter = TypedDict('InstallAnchorFilter', {
    'conceptRef': str,
    'values': NotRequired[Union[list[str], None]],
    'start': NotRequired[Union[str, None]],
    'end': NotRequired[Union[str, None]],
})

InstallScope = TypedDict('InstallScope', {
    'conceptCanonicalIds': NotRequired[Union[list[str], None]],
    'filters': NotRequired[list['InstallAnchorFilter']],
})

IntervalFact = TypedDict('IntervalFact', {
    'steps': int,
    'size': float,
    'differing': int,
    'equal': bool,
})

InvalidBytes = Literal['refuse', 'quarantineRows']

JoinGroup = TypedDict('JoinGroup', {
    'id': str,
    'kinds': list['AnchorConceptClassification'],
    'datasetIds': list[str],
    'conceptIds': list[str],
})

JsonArrays = Literal['json', 'explode']

JsonDecodePatch = TypedDict('JsonDecodePatch', {
    'kind': Literal['json'],
    'encoding': NotRequired[Union['EncodingId', None]],
    'compression': NotRequired[Union['Compression', None]],
    'orient': NotRequired[Union['JsonOrient', None]],
    'recordPath': NotRequired[Union[list[str], None]],
    'arrays': NotRequired[Union['JsonArrays', None]],
})

JsonOrient = Literal['records', 'lines', 'columns', 'index', 'split', 'values']

KeyFact = TypedDict('KeyFact', {
    'unique': bool,
    'duplicateKeys': int,
    'examples': NotRequired[list[str]],
})

KeyRange = TypedDict('KeyRange', {
    'min': Any,
    'max': Any,
})

KeyRole = Literal['primary', 'foreign']

KeySketchFact = TypedDict('KeySketchFact', {
    'values': int,
    'truncated': bool,
    'sketch': NotRequired[Union[str, None]],
    'ref': NotRequired[Union[str, None]],
})

LabelHierarchy = Literal['indent', 'bold']

Layout = Union['TableLayout', 'UnpivotLayout', 'MatrixLayout', 'ColumnLayout']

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

LibraryCapabilities = TypedDict('LibraryCapabilities', {
    'observationCadence': 'ObservationCadence',
    'updateCadence': NotRequired[Union[str, None]],
    'timeAxis': Literal['eventOccurrence', 'reportIngestion', 'observation'],
    'recordKind': Literal['event', 'aggregate', 'observation'],
    'locationKind': 'LibraryLocationKind',
    'entityDomain': NotRequired[Union[str, None]],
    'selections': NotRequired[dict[str, Any]],
    'provenanceUrls': NotRequired[list[str]],
    'limitations': NotRequired[list[str]],
})

LibraryLocationKind = Literal['country', 'point', 'station', 'region', 'series', 'global']

LibrarySource = TypedDict('LibrarySource', {
    'kind': Literal['library'],
    'layerId': str,
})

LineEnd = Literal['auto', 'lf', 'crlf', 'cr']

LlmSource = TypedDict('LlmSource', {
    'kind': Literal['llm'],
    'name': str,
})

LocationAdminLevel = Union[Literal['continent', 'postal_code'], 'MapLevel']

LocationDetectionSource = Literal['values', 'column_name', 'user']

LocationType = Union[Literal['latitude', 'longitude', 'coordinate', 'postal_code', 'address', 'airport_code', 'unlocode'], 'MapLevel', 'LocationAdminLevel']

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

MergeCommand = TypedDict('MergeCommand', {
    'op': Literal['merge'],
    'into': str,
    'from': list[str],
})

MethodChange = TypedDict('MethodChange', {
    'previousMethod': str,
    'changed': NotRequired[list['FactName']],
})

MonotoneDirection = Literal['increasing', 'decreasing']

MonotoneFact = TypedDict('MonotoneFact', {
    'direction': NotRequired[Union['MonotoneDirection', None]],
    'pairs': int,
    'exceptions': int,
    'resets': int,
    'perEntity': bool,
    'examples': NotRequired[list[str]],
})

NanFillStrategy = Literal['forward', 'interpolate', 'zero', 'drop', 'undefined', 'constant']

NewConcept = TypedDict('NewConcept', {
    'id': NotRequired[Union[str, None]],
    'name': str,
    'schemaFieldName': NotRequired[Union[str, None]],
    'schemaType': 'SchemaType',
    'schemaSubtype': NotRequired[Union['SchemaSubType', None]],
    'conceptKind': NotRequired['ConceptKind'],
    'description': NotRequired[Union[str, None]],
    'conceptClassification': NotRequired[Union['AnchorConceptClassification', None]],
    'metricSql': NotRequired[Union[str, None]],
    'derivedInfo': NotRequired[Union['DerivedConceptInfo', None]],
    'tags': NotRequired[list[str]],
    'bindings': NotRequired[list['BindingRef']],
    'ownerId': NotRequired[Union[str, None]],
    'canonicalIdentifier': NotRequired[Union[bool, None]],
    'trustTier': NotRequired[Union['TrustTier', None]],
    'ontologyRef': NotRequired[Union['OntologyRef', None]],
    'layerIds': NotRequired[list[str]],
})

NoHeader = TypedDict('NoHeader', {
    'by': Literal['none'],
})

NotMeasuredReason = Literal['internal']

NullBase = Literal['default', 'none']

NullRule = TypedDict('NullRule', {
    'use': 'NullBase',
    'add': list[str],
    'remove': list[str],
})

NumberBounds = Literal['null', 'value']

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

ObservationCadence = Literal['event', '15min', 'hour', 'day', 'week', 'month', 'quarter', 'year', 'irregular']

ObservedRange = TypedDict('ObservedRange', {
    'min': NotRequired[Union[str, None]],
    'max': NotRequired[Union[str, None]],
})

OnUnreadable = Literal['null', 'keepText']

OntologyCatalogEntry = TypedDict('OntologyCatalogEntry', {
    'conceptId': str,
    'schemaFieldName': str,
    'name': str,
    'description': NotRequired[Union[str, None]],
    'conceptKind': 'ConceptKind',
    'conceptClassification': NotRequired[Union['AnchorConceptClassification', None]],
    'schemaType': 'SchemaType',
    'schemaSubtype': NotRequired[Union['SchemaSubType', None]],
    'unit': NotRequired[Union[str, None]],
    'tags': NotRequired[list[str]],
    'layerIds': NotRequired[list[str]],
    'library': NotRequired[bool],
    'derived': NotRequired[bool],
    'ownerId': NotRequired[Union[str, None]],
    'updatedAt': NotRequired[Union[str, None]],
    'bindings': NotRequired[list['CatalogBinding']],
    'datasetIds': NotRequired[list[str]],
    'bindingCount': NotRequired[int],
    'proposalCount': NotRequired[int],
    'hasRules': NotRequired[bool],
    'concept': NotRequired[Union['OntologyConcept', None]],
})

OntologyCatalogPage = TypedDict('OntologyCatalogPage', {
    'ontologyVersion': int,
    'entries': list['OntologyCatalogEntry'],
    'total': int,
    'page': int,
    'pageSize': int,
    'datasets': NotRequired[list['CatalogDataset']],
    'stats': 'OntologyCatalogStats',
    'readKey': str,
})

OntologyCatalogStats = TypedDict('OntologyCatalogStats', {
    'total': int,
    'byKind': NotRequired[dict[str, Any]],
    'byClassification': NotRequired[dict[str, Any]],
    'byLayer': NotRequired[dict[str, Any]],
    'library': NotRequired[int],
    'unbound': NotRequired[int],
    'tags': NotRequired[list['CatalogTag']],
})

OntologyConcept = TypedDict('OntologyConcept', {
    '_id': str,
    'ownerId': NotRequired[str],
    'organisationId': str,
    'workspaceId': str,
    'name': str,
    'description': NotRequired[Union[str, None]],
    'conceptClassification': NotRequired[Union['AnchorConceptClassification', None]],
    'anchorConceptLinks': NotRequired[list[str]],
    'schemaFieldName': str,
    'canonicalIdentifier': NotRequired[Union[bool, None]],
    'schemaType': 'SchemaType',
    'schemaSubtype': NotRequired[Union['SchemaSubType', None]],
    'metadata': NotRequired['ConceptMetadata'],
    'lockedMetadataFields': NotRequired[list[str]],
    'detectedMetadata': NotRequired[Union['ConceptMetadata', None]],
    'editVersion': NotRequired[int],
    'fieldMappings': NotRequired[list['DatasetFieldMapping']],
    'derivedInfo': NotRequired[Union['DerivedConceptInfo', None]],
    'conceptKind': NotRequired['ConceptKind'],
    'metricSql': NotRequired[Union[str, None]],
    'relationshipRules': NotRequired[list['RelationshipRule']],
    'suppressedRelationshipRuleKeys': NotRequired[list[str]],
    'temporalPrerequisites': NotRequired[list[str]],
    'suggestedRole': NotRequired[Union['SuggestedRole', None]],
    'lockedConceptFields': NotRequired[list[str]],
    'detectedConceptStructure': NotRequired[Union['DetectedConceptStructure', None]],
    'trustTier': NotRequired[Union['TrustTier', None]],
    'ontologyRef': NotRequired[Union['OntologyRef', None]],
    'layerIds': NotRequired[list[str]],
    'tags': NotRequired[list[str]],
    'valueMappings': NotRequired[list['ConceptValueMapping']],
    'lastEditedBy': NotRequired[Union[str, None]],
    'lastEditedAt': NotRequired[Union[str, None]],
    'lineageDrift': NotRequired[Union[bool, None]],
    'consolidationQuarantined': NotRequired[Union[bool, None]],
    'createdAt': NotRequired[str],
    'updatedAt': NotRequired[str],
})

OntologyGraph = TypedDict('OntologyGraph', {
    'ontologyVersion': int,
    'classes': list['GraphClass'],
    'hubs': list['GraphHub'],
    'associations': list['GraphAssociation'],
    'edges': list['GraphEdge'],
    'metrics': list['GraphMetric'],
    'joinGroups': list['JoinGroup'],
})

OntologyRef = TypedDict('OntologyRef', {
    'ontologyId': str,
    'ontologyVersion': str,
    'canonicalId': str,
    'installScope': NotRequired[Union['InstallScope', None]],
})

OntologySuggestion = TypedDict('OntologySuggestion', {
    '_id': str,
    'workspaceId': str,
    'organisationId': str,
    'kind': 'SuggestionKind',
    'conceptIds': NotRequired[list[str]],
    'datasetId': NotRequired[Union[str, None]],
    'bindingProposal': NotRequired[Union['BindingProposal', None]],
    'anchorMergeProposal': NotRequired[Union['AnchorMergeProposal', None]],
    'exclusionProposal': NotRequired[Union['ExclusionProposal', None]],
    'compositeIdentityProposal': NotRequired[Union['CompositeIdentityProposal', None]],
    'valueMappingProposal': NotRequired[Union['ValueMappingProposal', None]],
    'replicaMergeProposal': NotRequired[Union['ReplicaMergeProposal', None]],
    'identifierClassificationProposal': NotRequired[Union['IdentifierClassificationProposal', None]],
    'conditionalRuleProposal': NotRequired[Union['ConditionalRuleProposal', None]],
    'roleProposal': NotRequired[Union['RoleProposal', None]],
    'derivedIdentityProposal': NotRequired[Union['DerivedIdentityProposal', None]],
    'label': NotRequired[Union[str, None]],
    'evidence': str,
    'confidence': float,
    'source': 'BindingSource',
    'conformance': NotRequired[Union['ConformanceReport', None]],
    'status': NotRequired['SuggestionStatus'],
    'dedupKey': str,
    'decidedBy': NotRequired[Union[str, None]],
    'decidedAt': NotRequired[Union[str, None]],
    'createdAt': NotRequired[str],
    'declaration': NotRequired[bool],
    'bulkAcceptable': NotRequired[bool],
})

OperationLineage = TypedDict('OperationLineage', {
    'opType': 'OperationType',
    'opId': str,
    'parentColumns': NotRequired[list[str]],
    'parentConceptIds': NotRequired[list[str]],
})

OperationType = Literal['SQL_QUERY', 'FILTER', 'AGGREGATE', 'TIME_SERIES_AGGREGATE', 'JOIN', 'TIME_SERIES_JOIN', 'CONCATENATE', 'SORT', 'SPLIT_COLUMN', 'DROP_COLUMNS', 'REMOVE_DUPLICATES', 'IMPUTE_NULLS', 'DROP_NULLS', 'REPLACE_VALUES', 'REPLACE_TYPE', 'CLIP_OUTLIERS', 'NORMALIZE_NUMERIC', 'MAP_CATEGORIES', 'TRANSPOSE', 'FREQUENCY_ANALYSIS', 'CYCLIC_AGGREGATE', 'DIFF', 'DATE_DIFF', 'CUMULATIVE', 'ARRAY_DECOMPOSE', 'ARRAY_CONSOLIDATE', 'ARRAY_EXPLODE', 'ARRAY_AGGREGATE', 'JSON_FLATTEN', 'NATIVE_QUERY', 'SELECT_COLUMNS', 'RENAME_COLUMNS', 'LIMIT', 'SAMPLE', 'COMPUTE', 'WINDOW', 'MERGE_CATEGORIES', 'FILL_MISSING_CATEGORIES', 'MERGE_DUPLICATES', 'HOLDOUT_SPLIT']

OutputRequestEvent = Union[Literal['output', 'buffer'], 'ConnectorWriteMode']

OverrideSurface = Literal['ui', 'api', 'agent', 'migration']

Overrun = Literal['truncate', 'refuse']

PackageLiveConnection = TypedDict('PackageLiveConnection', {
    'type': Literal['Data Library'],
    'sourceId': str,
    'sourceVersion': str,
    'binding': 'RequestBinding',
    'capabilities': NotRequired[Union['LibraryCapabilities', None]],
    'selections': NotRequired[dict[str, Any]],
    'allowStale': NotRequired[bool],
})

PackagePreview = TypedDict('PackagePreview', {
    'graph': 'OntologyGraph',
    'concepts': list['OntologyConcept'],
    'sources': list['PackageSource'],
})

PackageSource = TypedDict('PackageSource', {
    '_id': str,
    'name': str,
    'description': NotRequired[Union[str, None]],
    'dataFormat': NotRequired[Union[str, None]],
    'dataSource': NotRequired[Union[str, None]],
    'extension': NotRequired[Union[str, None]],
    'schemaEntries': NotRequired[list['PackageSourceColumn']],
    'documentCount': NotRequired[Union[int, None]],
    'totalSize': NotRequired[Union[int, None]],
    'connectionConfig': NotRequired[Union['PackageLiveConnection', None]],
    'grain': NotRequired[Union['DetectedGrain', None]],
})

PackageSourceColumn = TypedDict('PackageSourceColumn', {
    'field': str,
    'type': 'SchemaType',
    'subtype': NotRequired[Union['SchemaSubType', None]],
    'description': NotRequired[Union[str, None]],
    'unit': NotRequired[Union[str, None]],
})

ParquetDecodePatch = TypedDict('ParquetDecodePatch', {
    'kind': Literal['parquet'],
})

PercentScale = Literal['ratio', 'points']

PersonSource = TypedDict('PersonSource', {
    'kind': 'ActorKind',
    'userId': str,
    'runId': NotRequired[Union[str, None]],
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

PointBinding = TypedDict('PointBinding', {
    'latParam': str,
    'lonParam': str,
    'precision': NotRequired[int],
    'samplePoints': NotRequired[list['GeoPoint']],
})

ProvenanceSource = TypedDict('ProvenanceSource', {
    'name': str,
    'url': NotRequired[Union[str, None]],
    'licence': NotRequired[Union[str, None]],
    'attribution': NotRequired[Union[str, None]],
    'retrievedAt': NotRequired[Union[str, None]],
})

PublicGeocodeForward = TypedDict('PublicGeocodeForward', {
    'mode': Literal['forward'],
    'query': str,
    'limit': NotRequired[int],
})

PublicGeocodeLookup = Union['PublicGeocodeForward', 'PublicGeocodeReverse']

PublicGeocodeMatch = TypedDict('PublicGeocodeMatch', {
    'displayName': NotRequired[str],
    'lat': NotRequired[float],
    'lon': NotRequired[float],
    'countryCode': NotRequired[str],
    'country': NotRequired[str],
    'region': NotRequired[str],
    'county': NotRequired[str],
    'city': NotRequired[str],
    'postalCode': NotRequired[str],
    'confidence': NotRequired[float],
    'placeRank': NotRequired[int],
    'addressType': NotRequired[str],
})

PublicGeocodeRequest = TypedDict('PublicGeocodeRequest', {
    'workspaceId': str,
    'lookup': 'PublicGeocodeLookup',
})

PublicGeocodeResult = TypedDict('PublicGeocodeResult', {
    'mode': Literal['forward', 'reverse'],
    'matchStatus': Literal['matched', 'unmatched'],
    'matches': list['PublicGeocodeMatch'],
})

PublicGeocodeReverse = TypedDict('PublicGeocodeReverse', {
    'mode': Literal['reverse'],
    'lat': float,
    'lon': float,
    'limit': NotRequired[int],
})

PublicLibraryAttached = TypedDict('PublicLibraryAttached', {
    'pipelineRunId': str,
})

PublicLibraryEntry = TypedDict('PublicLibraryEntry', {
    'ontologyId': str,
    'name': str,
    'latestVersion': str,
    'manifests': list['FoundationalOntologyManifest'],
})

PublicLibraryList = TypedDict('PublicLibraryList', {
    'entries': list['PublicLibraryEntry'],
    'suggestions': list['PublicLibrarySuggestion'],
})

PublicLibraryPreview = TypedDict('PublicLibraryPreview', {
    'manifest': 'FoundationalOntologyManifest',
    'preview': 'PackagePreview',
})

PublicLibrarySuggestion = TypedDict('PublicLibrarySuggestion', {
    'ontologyId': str,
    'version': str,
    'score': float,
    'because': str,
})

PublicLocationEnrichment = TypedDict('PublicLocationEnrichment', {
    'workflowId': NotRequired[str],
    'status': NotRequired[str],
    'targets': NotRequired[list['PublicLocationTarget']],
})

PublicLocationTarget = TypedDict('PublicLocationTarget', {
    'conceptId': str,
    'kind': str,
    'locationType': 'LocationType',
    'fields': list[str],
})

PublicOntologyCatalogFilters = TypedDict('PublicOntologyCatalogFilters', {
    'conceptKinds': NotRequired[list['ConceptKind']],
    'classifications': NotRequired[list['AnchorConceptClassification']],
    'schemaTypes': NotRequired[list['SchemaType']],
    'tags': NotRequired[list[str]],
    'datasetIds': NotRequired[list[str]],
    'conceptIds': NotRequired[list[str]],
    'layerIds': NotRequired[list[str]],
    'hiddenLayerIds': NotRequired[list[str]],
    'bound': NotRequired[Union[bool, None]],
    'sortBy': NotRequired['CatalogSort'],
    'sortDir': NotRequired['SortDirection'],
})

PublicOntologyCommand = Union['AssertCommand', 'RetractCommand', 'DecideCommand', 'CreateCommand', 'MergeCommand', 'SplitCommand', 'DeleteCommand', 'RevertCommand']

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

ReferenceRole = Literal['primary', 'alternate']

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

ReplicaMergeProposal = TypedDict('ReplicaMergeProposal', {
    'measureConceptId': str,
    'datasetId': str,
    'field': str,
    'siblingName': str,
})

RequestBinding = TypedDict('RequestBinding', {
    'version': NotRequired[int],
    'time': NotRequired[Union['TimeBinding', None]],
    'entity': NotRequired[Union['EntityBinding', None]],
    'point': NotRequired[Union['PointBinding', None]],
    'fixedParams': NotRequired[dict[str, Any]],
    'probeParams': NotRequired[dict[str, Any]],
    'response': NotRequired['ResponseEcho'],
    'limits': NotRequired['RequestLimits'],
    'freshness': NotRequired['Freshness'],
})

RequestLimits = TypedDict('RequestLimits', {
    'requestsPerMinute': NotRequired[int],
    'maxRequestsPerQuery': NotRequired[int],
    'maxRowsPerQuery': NotRequired[int],
})

ResponseEcho = TypedDict('ResponseEcho', {
    'timeColumn': NotRequired[Union[str, None]],
    'timeFormat': NotRequired[Union[str, None]],
    'entityColumn': NotRequired[Union[str, None]],
    'latColumn': NotRequired[Union[str, None]],
    'lonColumn': NotRequired[Union[str, None]],
    'inject': NotRequired[list['Axis']],
})

RetractCommand = TypedDict('RetractCommand', {
    'op': Literal['retract'],
    'subject': 'FactSubject',
    'field': 'FactField',
    'value': NotRequired[Any],
})

RevertCommand = TypedDict('RevertCommand', {
    'op': Literal['revert'],
    'facts': list[str],
    'applies': NotRequired[list[str]],
})

RoleProposal = TypedDict('RoleProposal', {
    'conceptId': str,
    'field': str,
    'role': 'SuggestedRole',
    'rationale': str,
})

RuleSource = Literal['domain', 'statistical', 'schema', 'user', 'calendar']

RuleStrength = Literal['hard', 'soft']

RulesMarker = Literal['measured', 'pending', 'failed']

Rung = Literal['override', 'person', 'derived', 'library', 'detector', 'llm', 'default']

SampleRecord = TypedDict('SampleRecord', {
    'rows': int,
    'of': int,
    'recent': NotRequired[Union['RecentPart', None]],
    'random': 'RandomPart',
    'method': str,
})

ScalarFormulaNode = Union['ScalarTemplateNode', 'ScalarStructuralNode']

ScalarStructuralBlockType = Literal['binary', 'ifElse']

ScalarStructuralNode = TypedDict('ScalarStructuralNode', {
    'nodeId': str,
    'kind': NotRequired[Literal['structural']],
    'blockType': 'ScalarStructuralBlockType',
    'values': NotRequired[Union[dict[str, Any], None]],
    'children': NotRequired[dict[str, Any]],
})

ScalarTemplateNode = TypedDict('ScalarTemplateNode', {
    'nodeId': str,
    'kind': NotRequired[Literal['template']],
    'blockType': str,
    'values': NotRequired[Union[dict[str, Any], None]],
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

SentinelFact = TypedDict('SentinelFact', {
    'value': float,
    'count': int,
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

SortDirection = Literal['asc', 'desc']

SourceJoinConfig = TypedDict('SourceJoinConfig', {
    'joinType': NotRequired['SourceJoinType'],
    'strategy': NotRequired[Union[str, None]],
})

SourceJoinType = Literal['left', 'inner']

SplitCommand = TypedDict('SplitCommand', {
    'op': Literal['split'],
    'concept': str,
    'move': list['BindingRef'],
})

SplitFacts = TypedDict('SplitFacts', {
    'rows': int,
    'columns': dict[str, Any],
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

StateMade = TypedDict('StateMade', {
    'revision': str,
    'workspaceId': str,
    'twinProfile': NotRequired[Union['TwinProfile', None]],
    'preparedFrom': NotRequired[Union[str, None]],
    'preparedBy': NotRequired[Union[str, None]],
})

StateReadiness = TypedDict('StateReadiness', {
    'ready': bool,
    'waitingOn': NotRequired[list['FactName']],
    'failed': bool,
})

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

SuggestedRole = Literal['source', 'target']

SuggestionKind = Literal['binding', 'anchor_merge', 'replica_merge', 'group', 'value_mapping', 'exclusion', 'composite_identity', 'schema_family_merge', 'identifier_classification', 'conditional_rule', 'role_proposal', 'derived_identity', 'edge_table']

SuggestionStatus = Literal['pending', 'accepted', 'rejected']

SweptReference = TypedDict('SweptReference', {
    'collection': str,
    'documentId': str,
    'path': str,
    'conceptId': str,
    'replacement': NotRequired[Union[str, None]],
})

TableCheck = TypedDict('TableCheck', {
    'tableId': str,
    'status': 'FreshnessStatus',
})

TableColumnFacts = TypedDict('TableColumnFacts', {
    'name': str,
    'facts': 'ColumnFacts',
    'definition': NotRequired[Union['ColumnDefinition', None]],
    'lineage': NotRequired[Union['ColumnState', None]],
})

TableFactsView = TypedDict('TableFactsView', {
    'state': 'TableState',
    'facts': 'StateFacts',
    'columns': list['TableColumnFacts'],
    'settled': bool,
    'grain': NotRequired[Union['Grain', None]],
    'mapEdges': NotRequired[Union[list['MapEdges'], None]],
    'ontologyVersion': NotRequired[Union[int, None]],
})

TableLayout = TypedDict('TableLayout', {
    'kind': Literal['table'],
})

TableState = TypedDict('TableState', {
    'id': str,
    'tableId': str,
    'schemaVersion': str,
    'ordinal': int,
    'event': 'StateEvent',
    'rowCount': NotRequired[Union[int, None]],
    'bytes': NotRequired[Union[int, None]],
    'createdAt': str,
    'kept': NotRequired[Union[bool, None]],
    'ready': NotRequired[Union['StateReadiness', None]],
    'made': NotRequired[Union['StateMade', None]],
    'state': NotRequired[Union['VersionState', None]],
    'staleNotice': NotRequired[Union['StaleNotice', None]],
})

TimeBinding = TypedDict('TimeBinding', {
    'startParam': str,
    'endParam': str,
    'format': NotRequired[str],
    'endInclusive': NotRequired[bool],
    'granularity': NotRequired['TimeGranularity'],
    'maxSpan': NotRequired[str],
    'chunk': NotRequired[Union[str, None]],
})

TimeGranularity = Literal['hour', 'day', 'week', 'month', 'none']

TrailingDelimiter = Literal['drop']

TrailingText = Literal['refuse', 'ignore']

TrendFact = TypedDict('TrendFact', {
    'slopePerSecond': float,
    'r2': float,
    'rows': int,
})

TrustTier = Literal['exploratory', 'curated_pending', 'curated']

TwinProfile = Literal['static', 'temporal', 'panel_temporal', 'panel_static', 'equation_discovery', 'causal_discovery_static', 'causal_discovery_temporal']

TypeFact = TypedDict('TypeFact', {
    'logical': 'SchemaType',
    'stored': str,
    'unread': int,
})

UnpivotLayout = TypedDict('UnpivotLayout', {
    'kind': Literal['unpivot'],
    'labelHeader': NotRequired[Union[str, None]],
    'unpivotLabels': list[str],
})

UnresolvedValue = TypedDict('UnresolvedValue', {
    'value': str,
    'count': int,
})

ValueClass = Literal['continuous', 'sparse_event', 'bursty', 'binary_indicator']

ValueCount = TypedDict('ValueCount', {
    'value': str,
    'count': int,
})

ValueMappingEntry = TypedDict('ValueMappingEntry', {
    'rawValue': str,
    'canonicalValue': str,
    'rows': NotRequired[int],
    'matchSource': NotRequired['ValueMatchSource'],
    'score': NotRequired[Union[float, None]],
})

ValueMappingProposal = TypedDict('ValueMappingProposal', {
    'conceptId': str,
    'datasetId': str,
    'field': str,
    'entries': list['ValueMappingEntry'],
})

ValueMatchSource = Literal['exact_normalized', 'fuzzy', 'llm']

VersionState = Literal['building', 'complete']

ViewSnapshot = TypedDict('ViewSnapshot', {
    'sources': NotRequired[list[dict[str, Any]]],
    'operations': NotRequired[list[dict[str, Any]]],
    'outputColumn': str,
})

Watermark = TypedDict('Watermark', {
    'column': str,
    'value': str,
    'rowCount': NotRequired[Union[int, None]],
    'relationRows': NotRequired[Union[int, None]],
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
