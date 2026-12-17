"""Every prompt states what it changes and waits for approval on each destructive tool it names (CONN-GRAFANA-MCP-R014)."""

from __future__ import annotations

import asyncio
import functools
import json
from pathlib import Path

import pytest

pytestmark = [pytest.mark.spec("CONN-GRAFANA-MCP-R014")]

PROMPTS = Path(__file__).resolve().parents[1] / "grafana_mcp" / "prompts"
MARK = "Changes and approval:"
#: Tools the audit found able to send, publish, delete, pay, sign or run code,
#: or to overwrite existing data. Each must carry the destructive declaration
#: so the caller's approval rules apply.
DECLARED_GATED = ('grafana_add_activity_to_incident', 'grafana_agento11y_manage_eval_collections', 'grafana_agento11y_manage_eval_rules', 'grafana_agento11y_manage_evaluators', 'grafana_agento11y_manage_experiments', 'grafana_agento11y_manage_test_suites', 'grafana_alerting_routing_write', 'grafana_alerting_rules_write', 'grafana_alerting_silences_write', 'grafana_ask_assistant', 'grafana_create_annotation', 'grafana_create_datasource', 'grafana_create_folder', 'grafana_create_incident', 'grafana_create_notebook', 'grafana_create_snapshot', 'grafana_delete_annotation', 'grafana_delete_notebook', 'grafana_delete_snapshot', 'grafana_grafana_api_request', 'grafana_install_plugin', 'grafana_query_influxdb', 'grafana_query_sql', 'grafana_update_alert_group', 'grafana_update_annotation', 'grafana_update_dashboard', 'grafana_update_datasource', 'grafana_update_incident', 'grafana_update_notebook')


@functools.cache
def _served():
    tools: dict = {}
    # Upstream tools are served by a child process that is not started here, so
    # their declared flag stands for them (the connector's own declaration).
    from types import SimpleNamespace

    from grafana_mcp.connector_contracts import UPSTREAM_TOOLS

    for tool in UPSTREAM_TOOLS:
        tools[tool.name] = SimpleNamespace(
            annotations=SimpleNamespace(destructive_hint=tool.destructive)
        )
    return tools


def _destructive(tools) -> set[str]:
    return {
        name
        for name, tool in tools.items()
        if getattr(tool.annotations, "destructive_hint", None) is True
    }


def _documents() -> dict[str, dict]:
    return {
        path.stem: json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(PROMPTS.glob("*.json"))
    }


def approval_gaps(document: dict, destructive: set[str]) -> list[str]:
    """What a prompt lacks for the destructive tools it names."""
    agent = document.get("agent") or {}
    text = json.dumps(document)
    named = {t for t in destructive if t in text}
    listed = {
        entry.removeprefix("call ")
        for entry in (agent.get("guardrails") or {}).get("approval_required") or []
    }
    gaps = [f"{tool} is not listed for approval" for tool in sorted(named - listed)]
    directive = document.get("instructions", {}).get("core_directive", "")
    if named and "approval" not in directive.lower():
        gaps.append("the directive does not say approval is needed")
    return gaps


def test_every_gated_tool_carries_its_declaration():
    tools = _served()
    missing = [t for t in DECLARED_GATED if t not in tools]
    assert missing == [], missing
    assert set(DECLARED_GATED) <= _destructive(tools)


def test_every_prompt_waits_for_approval_on_the_destructive_tools_it_names():
    destructive = _destructive(_served())
    for name, document in _documents().items():
        assert approval_gaps(document, destructive) == [], name


def test_every_prompt_states_what_it_changes_and_what_waits():
    for name, document in _documents().items():
        directive = document["instructions"]["core_directive"]
        assert MARK in directive, name


def test_a_prompt_that_drops_the_approval_is_refused():
    destructive = sorted(_destructive(_served()))
    assert destructive, "the connector declares no destructive tool"
    tool = destructive[0]
    bare = {
        "instructions": {"core_directive": f"Call {tool} now."},
        "agent": {"tools": [tool], "guardrails": {"approval_required": []}},
    }
    assert approval_gaps(bare, {tool}) == [f"{tool} is not listed for approval", "the directive does not say approval is needed"]
    covered = {
        "instructions": {"core_directive": f"Call {tool} only after approval."},
        "agent": {"tools": [tool], "guardrails": {"approval_required": [f"call {tool}"]}},
    }
    assert approval_gaps(covered, {tool}) == []
