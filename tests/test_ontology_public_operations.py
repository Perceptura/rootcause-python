"""Ontology scripts reach published operations and preserve their typed wire results."""

import json

import httpx
import pytest

from rootcause.ontology import Ontology
from rootcause.errors import InvalidArgumentError


def test_describe_reads_the_generated_catalog(api, transport):
    api.on("POST", "/api/v1/ontology/ws/read/catalog", {"entries": [], "total": 0, "ontologyVersion": 4})
    result = Ontology(transport, "ws").describe(search="revenue", page=2, page_size=20)
    assert result["ontologyVersion"] == 4
    assert api.body_of("POST", "/read/catalog") == {"search": "revenue", "page": 2, "pageSize": 20, "withConcepts": True}


def test_apply_and_preview_use_separate_public_operations(api, transport):
    commands = [{"op": "create", "concept": {"name": "Revenue", "schemaType": "Number"}}]
    for action, dry_run in [("preview", True), ("apply", False)]:
        api.on("POST", f"/api/v1/ontology/ws/{action}", {"ontologyVersion": 4, "dryRun": dry_run})
    onto = Ontology(transport, "ws")
    assert onto.preview_mutations(commands)["dryRun"] is True
    assert onto.apply(commands)["dryRun"] is False
    assert all(json.loads(r.content) == {"commands": commands} for r in api.requests)


def test_library_and_fact_operations(api, transport):
    api.on("GET", "/api/v1/ontology/ws/library", {"entries": []})
    api.on("POST", "/api/v1/ontology/ws/library/preview", {"manifest": {"name": "Climate"}, "preview": {"concepts": []}})
    api.on("POST", "/api/v1/ontology/ws/library/attach", {"pipelineRunId": "run-1"})
    api.on("GET", "/api/v1/ontology/ws/facts/state-1", {"columns": [], "ontologyVersion": 4})
    api.on("POST", "/api/v1/ontology/ws/facts/override", {"ontologyVersion": 5})
    onto = Ontology(transport, "ws")
    assert onto.search_library()["entries"] == []
    assert onto.preview("climate")["manifest"]["name"] == "Climate"
    assert onto.attach("climate")["pipelineRunId"] == "run-1"
    assert onto.facts("state-1")["ontologyVersion"] == 4
    assert onto.override_fact("table-1", "amount", "unit", "currency_usd", reason="Amounts are dollars")["ontologyVersion"] == 5
    assert api.body_of("POST", "/facts/override") == {"tableId": "table-1", "column": "amount", "fact": "unit", "value": "currency_usd", "reason": "Amounts are dollars", "clear": False}


def test_enrichment_returns_the_job_handle(api, transport):
    api.on("POST", "/api/v1/ontology/ws/enrich-location", {"workflowId": "geo-1", "status": "started", "targets": []})
    assert Ontology(transport, "ws").enrich_location("table-1")["workflowId"] == "geo-1"


@pytest.mark.parametrize("arguments, body", [
    ({"query": "Munich"}, {"mode": "forward", "query": "Munich", "limit": 5}),
    ({"lat": 48.1351, "lon": 11.582, "limit": 1}, {"mode": "reverse", "lat": 48.1351, "lon": 11.582, "limit": 1}),
])
def test_geocode_uses_the_location_operation(api, transport, arguments, body):
    result = {"mode": body["mode"], "matchStatus": "matched", "matches": [{"city": "Munich", "countryCode": "DE"}]}
    api.on("POST", "/api/v1/ontology/ws/geocode", result)
    assert Ontology(transport, "ws").geocode_place(**arguments) == result
    assert api.body_of("POST", "/geocode") == {"lookup": body}


@pytest.mark.parametrize("arguments", [{}, {"lat": 1}, {"lon": 2}, {"query": "Munich", "lat": 1}, {"query": "Munich", "lat": 1, "lon": 2}])
def test_geocode_requires_exactly_one_complete_mode(api, transport, arguments):
    with pytest.raises(InvalidArgumentError):
        Ontology(transport, "ws").geocode_place(**arguments)
    assert not api.requests


def test_geocode_keeps_unmatched_distinct_from_failure(api, transport):
    result = {"mode": "forward", "matchStatus": "unmatched", "matches": []}
    api.on("POST", "/api/v1/ontology/ws/geocode", result)
    assert Ontology(transport, "ws").geocode_place("Unknown place") == result


def test_surface_exposes_writes_for_confirmation():
    from importlib.resources import files

    surface = json.loads(files("rootcause.sandbox").joinpath("surface.json").read_text())
    methods = surface["classes"]["Ontology"]["methods"]
    for method in ("apply", "attach", "override_fact", "enrich_location"):
        assert methods[method]["mutates"] is True
    for method in ("describe", "preview_mutations", "search_library", "preview", "facts", "geocode_place"):
        assert methods[method]["mutates"] is False
    assert methods["apply"]["sandbox_return"] == "value"
    assert methods["apply"]["returns"] == "ApplyResult"
    assert methods["apply"]["routes"] == [["POST", "/ontology/{workspace_id}/apply"]]
    stub = files("rootcause.sandbox").joinpath("rootcause.pyi").read_text()
    assert "ApplyResult = TypedDict(" in stub
    assert "commands: list[PublicOntologyCommand]" in stub


def test_library_search_keeps_workspace_joinability(api, transport):
    suggestions = [{"ontologyId": "climate", "version": "1", "score": 0.8, "because": "Country and time overlap"}]
    api.on("GET", "/api/v1/ontology/ws/library", {"entries": [{"ontologyId": "climate", "name": "Climate", "latestVersion": "1", "manifests": [{"version": "1", "name": "Climate"}]}], "suggestions": suggestions})
    result = Ontology(transport, "ws").search_library("climate")
    assert result["suggestions"] == suggestions
    assert result["entries"][0]["ontologyId"] == "climate"


def test_library_search_ranks_terms_but_does_not_hide_every_package(api, transport):
    entries = [
        {"ontologyId": "climate", "name": "Climate", "latestVersion": "1", "manifests": [{"version": "1", "name": "Climate"}]},
        {"ontologyId": "macro", "name": "Macroeconomics", "latestVersion": "1", "manifests": [{"version": "1", "name": "Macroeconomics", "description": "GDP by country"}]},
    ]
    def search(request):
        query = request.url.params["query"]
        return httpx.Response(200, json={"entries": [entries[1]] if query == "GDP Germany Japan" else entries, "suggestions": []})

    api.on("GET", "/api/v1/ontology/ws/library", search)
    onto = Ontology(transport, "ws")
    assert [entry["ontologyId"] for entry in onto.search_library("GDP Germany Japan")["entries"]] == ["macro"]
    assert onto.search_library("unrecognised")["entries"] == entries
    assert [request.url.params["query"] for request in api.requests] == ["GDP Germany Japan", "unrecognised"]


def test_search_keeps_server_order_even_when_manifest_copy_disagrees(api, transport):
    entries = [
        {"ontologyId": "first", "name": "First", "latestVersion": "1", "manifests": [{"version": "1"}]},
        {"ontologyId": "second", "name": "Second", "latestVersion": "1", "manifests": [{"version": "1", "description": "coverage"}]},
    ]
    api.on("GET", "/api/v1/ontology/ws/library", {"entries": entries, "suggestions": []})
    assert Ontology(transport, "ws").search_library("coverage")["entries"] == entries
