"""CONN-GRAFANA-MCP-R010: the connector declares its whole surface.

The declaration names a contract step for every snapshot tool and every
connector-native tool, links every prompt and skill to a task, locates the
data, serves a business role, and every packaged prompt is a complete agent
definition. Gated tools carry the write refusals.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from scion_sdk.surface_contracts import load_surface
from scion_sdk.testing.surface_check import surface_check

from grafana_mcp.content_gen.sources import load_snapshot
from grafana_mcp.governance import GATED_TOOLS, WRITES_DISABLED, policy_class

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = "grafana_mcp"

pytestmark = pytest.mark.spec("CONN-GRAFANA-MCP-R010")


def _declaration():
    declaration = load_surface(PACKAGE)
    assert declaration is not None
    return declaration


def test_served_surface_has_no_finding() -> None:
    assert surface_check(PACKAGE) == []


def test_every_snapshot_tool_is_declared_and_stepped() -> None:
    snapshot = load_snapshot(ROOT / "content" / "snapshots" / "grafana.tools.json")
    declaration = _declaration()
    expected = {f"grafana_{tool.name}" for tool in snapshot.tools}
    assert {t.name for t in declaration.upstream_tools} == expected
    stepped = {s.tool for c in declaration.contracts for s in c.steps}
    assert expected <= stepped
    assert {"handshake", "registry_status"} <= stepped


def test_gated_tools_declare_the_write_refusals() -> None:
    declaration = _declaration()
    steps = {s.tool: s for c in declaration.contracts for s in c.steps}
    for tool in GATED_TOOLS:
        step = steps[f"grafana_{tool}"]
        assert "confirm" in step.params
        assert WRITES_DISABLED in {r.code for r in step.refusals}
    assert not any(r for r in steps["grafana_search_dashboards"].refusals)
    destructive = {t.tool for t in declaration.upstream_tools if t.destructive}
    assert destructive == {t for t in GATED_TOOLS if policy_class(t) == "write"}


def test_business_role_has_its_prompt_and_operator_exists() -> None:
    declaration = _declaration()
    assert [r.name for r in declaration.roles] == ["sre_oncall"]
    prompts = {
        p.stem: json.loads(p.read_text(encoding="utf-8"))
        for p in (ROOT / PACKAGE / "prompts").glob("*.json")
    }
    kinds = {name: doc["agent"]["kind"] for name, doc in prompts.items()}
    assert kinds["grafana-operator"] == "operator"
    assert kinds["grafana-sre_oncall"] == "business-role"
    assert prompts["grafana-sre_oncall"]["agent"]["business_role"] == "sre_oncall"
