"""CONN-GRAFANA-MCP-R009: the ontology rollup parses and carries the pack.

The rendered Turtle parses with a strict reader and carries the app
individual, the pack classes with their dual-namespace parent edges, one
use-case individual per functionality and one tool-use contract each.
"""

from __future__ import annotations

import pytest
from rdflib import RDF, Graph, Namespace, URIRef

from grafana_mcp.content_gen.ontology import render_ontology

pytestmark = pytest.mark.spec("CONN-GRAFANA-MCP-R009")

APP = Namespace("https://knuckles-team.github.io/ontology/connector/grafana#")


@pytest.fixture
def graph(source_and_snapshot) -> Graph:
    source, snapshot = source_and_snapshot
    text = render_ontology(source, snapshot)
    graph = Graph()
    graph.parse(data=text, format="turtle")
    return graph


def test_ontology_parses(graph: Graph) -> None:
    assert len(graph) > 0


def test_ontology_carries_the_app_individual(graph: Graph) -> None:
    from rdflib import Literal

    app_individual = APP.app
    assert (app_individual, RDF.type, APP.GrafanaApp) in graph
    assert (app_individual, APP.appNamespace, Literal("grafana")) in graph


def test_ontology_carries_the_pack_classes(graph: Graph) -> None:
    for cls, parents in {
        APP.GrafanaApp: (
            URIRef("https://knuckles-team.github.io/ontology/core#Application"),
        ),
        APP.GrafanaTool: (
            URIRef("https://knuckles-team.github.io/ontology/core#Tool"),
        ),
        APP.GrafanaUseCase: (
            URIRef("https://knuckles-team.github.io/ontology/core#Task"),
        ),
    }.items():
        assert (cls, RDF.type, URIRef("http://www.w3.org/2002/07/owl#Class")) in graph
        for parent in parents:
            assert (
                cls,
                URIRef("http://www.w3.org/2000/01/rdf-schema#subClassOf"),
                parent,
            ) in graph


def test_ontology_carries_domain_classes_with_allowed_parents(graph: Graph) -> None:
    for name, parent in {
        "Dashboard": "CreativeWork",
        "AlertRule": "Artifact",
        "Incident": "Document",
        "Datasource": "Artifact",
        "LogStream": "Document",
    }.items():
        cls = APP[name]
        core = URIRef(f"https://knuckles-team.github.io/ontology/core#{parent}")
        assert (
            cls,
            URIRef("http://www.w3.org/2000/01/rdf-schema#subClassOf"),
            core,
        ) in graph


def test_own_addresses_are_the_connectors_and_parents_are_core(graph: Graph) -> None:
    own = {str(s) for s in graph.subjects() if isinstance(s, URIRef)}
    parents = {
        str(o)
        for o in graph.objects(
            None, URIRef("http://www.w3.org/2000/01/rdf-schema#subClassOf")
        )
    }
    base = "https://knuckles-team.github.io/ontology"
    assert own
    assert parents
    assert {a for a in own if not a.startswith(f"{base}/connector/grafana")} == set()
    assert {a for a in parents if not a.startswith(f"{base}/core#")} == set()


def test_ontology_carries_use_cases_and_contracts(
    graph: Graph, source_and_snapshot
) -> None:
    import re

    from rdflib import Literal

    from grafana_mcp.content_gen.sources import skill_name

    source, _ = source_and_snapshot
    app_individual = APP.app
    for func in source.functionalities:
        slug = re.sub(r"[^A-Za-z0-9_]+", "_", func.name).strip("_")
        use_case = APP[f"use_case_{slug}"]
        assert (use_case, RDF.type, APP.GrafanaUseCase) in graph
        assert (use_case, APP.forApp, app_individual) in graph
        assert (
            use_case,
            APP.usesSkill,
            Literal(skill_name(source.app, func.name)),
        ) in graph
        assert (
            use_case,
            APP.hasPrompt,
            Literal(f"{source.app}-{func.name}"),
        ) in graph
        contract = APP[f"contract_{slug}"]
        assert (contract, RDF.type, APP.ToolUseContract) in graph
        assert (contract, APP.contractFor, use_case) in graph
        # Every namespaced tool of the functionality is listed.
        listed = {str(o) for o in graph.objects(use_case, APP.usesToolName)}
        for tool in func.tools:
            assert f"grafana_{tool}" in listed
