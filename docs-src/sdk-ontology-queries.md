# Ontology Queries

The ontology is the workspace's semantic layer: concepts are the shared meaning of columns across sources, and the query engine joins, filters, and aggregates through them so you never hand-write reconciliation SQL. This guide queries it from Python; outputs shown are real transcripts.

## Concepts

Every upload gets concepts during ingest. List them, or grab one by name with tab completion:

```python
>>> ws = rc.workspace("Customer Analytics")
>>> onto = ws.ontology
>>> onto.concepts
                      id             name    type classification  sources
0  5Z8yb2XPu9LwDHAUdexjv          Revenue  Number           None        1
1  AFpGasdD0EqEP0hmduLHN  Marketing Spend  Number           None        1
2  ML8Ign3fzxIFhQeyEQcwy      Seasonality  Number           None        1
3  uYGwvfVLj9ND4SCTIaAWc            Leads  Number           None        1

>>> onto["Revenue"]["id"]
'5Z8yb2XPu9LwDHAUdexjv'
```

## Anchor SQL

Queries are Anchor SQL: SQL over concepts, not tables. Reference a concept by quoted name and the ontology plans the joins across every mapped source — there is no table to `FROM` and no `JOIN` to write:

```python
>>> result = onto.sql('SELECT "Revenue", "Leads" WHERE "Revenue" >= 300 ORDER BY "Revenue" DESC')
>>> result
AnchorSqlResult(rows=134)
>>> result.to_frame().head()
   revenue  leads
0    542.6  237.2
1    540.7  234.9
2    537.4  238.2
3    505.5  218.8
4    492.2  210.6
```

`to_frame()` pages through the full result transparently (drive pages by hand with `result.next_start_key` passed back as `start_key=`). The result also carries everything the planner decided:

```python
>>> result.warnings      # e.g. a join over a low-cardinality key
[]
>>> result.plan          # scope, spine, join and grain chips, plus the join strategy
>>> result.units         # unit id per column, where the ontology knows one
```

The reserved anchors are `entity`, `time` and `location`; `time` and `location` additionally take grains (`time(month)`, `location(country)`) while `entity` is used bare. Aggregates group and filter as in SQL, and metrics defined in the workspace go by name verbatim:

```python
>>> onto.sql('SELECT "customer", sum("Revenue") GROUP BY "customer" ORDER BY sum("Revenue") DESC').to_frame()
>>> onto.sql('SELECT time(month), avg("Monthly Charges") WHERE "Contract" = \'Month-to-month\' GROUP BY time(month)').to_frame()
```

`FROM` is scope sugar only — `FROM source:"shipments"` narrows which source answers, it never names a table.

## Metadata commands

`SHOW CONCEPTS`, `SHOW METRICS`, `SHOW SOURCES` and `DESCRIBE "x"` answer what there is to query, as rows:

```python
>>> onto.sql("SHOW CONCEPTS").to_frame()
>>> onto.sql('DESCRIBE "Revenue"').to_frame()
```

## When a statement is refused

A refused statement raises `AnchorSqlError` carrying the structured compile error — the machine `code`, the offending `span`, near-miss `candidates`, and a `suggested_query` when the engine has one:

```python
>>> onto.sql('SELECT "Revenu"')
AnchorSqlError: [unknown_concept] Unknown concept "Revenu". Closest matches: Revenue
```

## Over the REST API

The same engine is one endpoint, `POST /api/v1/workspaces/{wsId}/ontology/query`:

```bash
curl -X POST "https://sandbox.rootcause.ai/api/v1/workspaces/ws_123/ontology/query" \
  -H "Authorization: Bearer pk_your_key" \
  -H "Content-Type: application/json" \
  -d '{"anchorSql": "SELECT \"Revenue\" WHERE \"Region\" = '\''US'\''", "limit": 100}'
```

It always answers 200 with a union under `data` discriminated by `ok` and `kind`: rows responses carry `rows`, `columns`, `units`, `rowCount`, the compiled `plan`, `warnings` and `nextStartKey` (pass back as `startKey` for the next page); SHOW/DESCRIBE answer a `metadata` listing; refused statements answer `ok: false` with the structured error. Requires the `ontology:read` scope.

## Next steps

* [Working with Digital Twins](sdk-working-with-twins.md)
* [Python API Reference](sdk-api-reference.md)
* [REST API Reference](../api-and-integrations/rest-api-reference/)

## Inspect and repair the ontology

Use the catalog to find concepts and their real identifiers. It is paged on the server and returns
generated dictionary types; `graph()` shows connections and `inspect_concept()` shows a concept's
statements, proposals and readers.

```python
import rootcause as rc

ws = rc.workspace("Customer Analytics")
page = ws.ontology.describe(search="Revenue", page_size=20)
for entry in page["entries"]:
    detail = ws.ontology.inspect_concept(entry["conceptId"])
    print(entry["name"], detail)
```

To add a concept, preview the exact commands, then apply them:

```python
commands = [{"op": "create", "concept": {
    "name": "Net operating margin", "schemaType": "Number",
    "description": "Operating profit divided by revenue",
}}]
preview = ws.ontology.preview_mutations(commands)
print(preview)
result = ws.ontology.apply(commands, cause="Add the operating margin concept")
print(result)
```

The authenticated caller supplies identity. The public body cannot override the actor, credential or
surface. Every command keeps its access check: merge and delete need full standing. The code-mode
host asks for confirmation before writes; an ordinary Python SDK call writes under its credential.
Preview never writes, and may still refuse commands the credential could not apply.

## Find and attach curated data

Search the Foundational Ontologies Library and compare the workspace joinability suggestions as
well as the manifests. A suggestion's `score` and `because` come from the platform's existing scorer.
Keyword ranking runs on the server through the same Library catalog search used by the agent.
The SDK preserves its order and does not search raw manifest dictionaries. Terms shorter than three
characters are ignored; an unmatched query returns the catalog. Keyword matching alone does not
prove that a package joins your data.

```python
library = ws.ontology.search_library("macroeconomics")
print(library["suggestions"])
package = library["entries"][0]
preview = ws.ontology.preview(package["ontologyId"], version=package["latestVersion"])
print(preview["manifest"])
```

Check the manifest's anchors, time coverage, provenance and licences for your use, then attach that
same version:

```python
job = ws.ontology.attach(package["ontologyId"], version=package["latestVersion"])
print(job["pipelineRunId"])
```

This returns the started workflow's identifier. It does not wait for attachment. Wait for the
workflow to finish before relying on its sources and concepts.

## Correct a column's meaning

Use the exact state identifier returned with a source or dataset version to read its stored facts.
An override is a statement about a column binding; it does not rename or alter its shared concept.

```python
facts = ws.ontology.facts(state_id)
print([(column["name"], column["facts"]) for column in facts["columns"]])
ws.ontology.override_fact(
    table_id, "gross", "unit", "currency_usd",
    reason="The source export records US dollar amounts",
)
```

`table_id` and `state_id` above are identifiers from the source or dataset you selected. Setting an
override needs a value and reason. Measured-only facts cannot be overridden. Built versions keep
their frozen meaning until rebuilt. To remove this binding's override:

```python
ws.ontology.override_fact(table_id, "gross", "unit", clear=True)
```

## Enrich location columns

When a geographic query reports that enrichment is needed, start the existing location workflow
for that table. Limit it to concept identifiers if only some locations need work:

```python
job = ws.ontology.enrich_location(table_id, concept_ids=[location_concept_id])
print(job)
```

Wait for the workflow to finish before retrying the geographic query. The API returns the registered
`configuration_missing` error when geocoding is disabled. Full provenance chain expansion is not
exposed by this SDK yet.


## Resolve a place or coordinates

On a deployment serving the location operation, resolve a name before building a geographic filter:

```python
place = ws.ontology.geocode_place("Munich")
if place["matchStatus"] == "matched":
    print(place["matches"][0]["lat"], place["matches"][0]["lon"])

area = ws.ontology.geocode_place(lat=48.1351, lon=11.582, limit=1)
print(area["matches"])
```

Choose exactly one mode: a name, or both coordinates. An unmatched lookup returns an empty list;
a disabled provider or failed lookup returns a registered API error. This call reads and does not
start the table-enrichment workflow. The SDK and public route are ready for the Rust location owner;
that backend integration is still pending in spec 016's ontology continuation.
