"""CONN-GRAFANA-MCP-R013: a dashboard links to the service its folder names."""

from __future__ import annotations

import pytest
from link_support import emit, key_nodes, link_edges, served_declaration
from scion_sdk.ingest.live_declaration import build_declaration, load_declaration
from scion_sdk.links import declaration_problem, get_contract, normalize_key

from grafana_mcp import connector_contracts, connector_sources

PACKAGE = "grafana_mcp"
SOURCE = "grafana-dashboards"
CONTRACT = "service-slo-link"


def _dashboard(uid: str, folder: object) -> dict[str, object]:
    """One record of the dashboard search, in the shape the search API documents."""
    return {
        "uid": uid,
        "title": f"{uid} overview",
        "type": "dash-db",
        "tags": ["prod"],
        "folderUid": "f-1",
        "folderTitle": folder,
    }


# spec: CONN-GRAFANA-MCP-R013
@pytest.mark.spec("CONN-GRAFANA-MCP-R013")
def test_the_source_declares_a_reference_edge_of_the_contract() -> None:
    spec = load_declaration(PACKAGE).source(SOURCE)
    assert spec is not None
    (edge,) = spec.edges
    assert (edge.contract, edge.role) == (CONTRACT, "reference")
    assert edge.relationship == get_contract(CONTRACT).reference_relationship
    assert edge.target_field == "folderTitle"
    assert declaration_problem(CONTRACT, "reference", spec.record_type) is None


# spec: CONN-GRAFANA-MCP-R013
@pytest.mark.spec("CONN-GRAFANA-MCP-R013")
def test_the_source_reads_a_tool_the_connector_proxies() -> None:
    declared = {
        "UPSTREAM_TOOLS": tuple(t.name for t in connector_contracts.UPSTREAM_TOOLS),
        "SOURCES": connector_sources.SOURCES,
    }
    declaration = build_declaration("grafana-mcp", (), declared=declared)
    assert declaration.source(SOURCE) is not None


# spec: CONN-GRAFANA-MCP-R013
@pytest.mark.spec("CONN-GRAFANA-MCP-R013")
@pytest.mark.parametrize(
    "raw",
    ["Billing Service", "billing-service", " BILLING_SERVICE ", "billing.service"],
)
def test_the_emitted_key_is_the_contracts_own_key(raw: str) -> None:
    report, changes = emit(PACKAGE, SOURCE, [_dashboard("d-1", raw)])
    key = normalize_key(get_contract(CONTRACT), raw)
    assert key == "service:billing-service"
    node_id = f"linkkey:{CONTRACT}:{key}"
    assert report.state == "completed"
    assert key_nodes(changes) == {node_id: {"contract": CONTRACT, "key": key}}
    assert link_edges(changes) == {("d-1", "observesService", node_id)}


# spec: CONN-GRAFANA-MCP-R013
@pytest.mark.spec("CONN-GRAFANA-MCP-R013")
def test_an_unusable_key_refuses_one_edge_and_not_the_run() -> None:
    report, changes = emit(
        PACKAGE,
        SOURCE,
        [_dashboard("d-1", "!!!"), _dashboard("d-2", "Billing Service")],
    )
    assert report.state == "completed"
    assert report.link_refusals == 1
    (sample,) = report.link_refusal_samples
    assert (sample.record_id, sample.code) == ("d-1", "LINK_KEY_INVALID")
    assert {source for source, _, _ in link_edges(changes)} == {"d-2"}


@pytest.mark.spec("CONN-GRAFANA-MCP-R013")
def test_the_served_resources_declare_the_edge() -> None:
    """The declaration read back from connector://resources keeps the edge."""
    spec = served_declaration(PACKAGE).source(SOURCE)
    assert spec is not None
    (edge,) = spec.edges
    assert (edge.contract, edge.role, edge.relationship) == (
        "service-slo-link",
        "reference",
        "observesService",
    )
