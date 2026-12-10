"""CONN-GRAFANA-MCP-R005: every write-capable tool gates.

With the operator switch closed every gated call is refused with an
actionable payload and the child receives nothing. With the switch open
a gated call needs ``confirm=true`` on the very call. The ``confirm``
parameter is injected into gated schemas at list time and stripped
before dispatch, so the child never sees it.
"""

from __future__ import annotations

import asyncio

import pytest
from fastmcp import Client
from scion_sdk.mcp.call_context import APPROVAL_META_KEY

from grafana_mcp.content_gen.sources import tool_names
from grafana_mcp.governance import (
    GATED_TOOLS,
    GENERATION_TOOLS,
    READ_TOOLS_COUNT,
    WRITE_TOOLS,
    WRITES_DISABLED,
    policy_class,
)
from grafana_mcp.mcp_server import build_server

pytestmark = pytest.mark.spec("CONN-GRAFANA-MCP-R005")

# The gateway attaches an approval reference to a call of a destructive tool;
# the SDK refuses such a call without one, before the connector's own gate.
APPROVED = {APPROVAL_META_KEY: "approved-by-gateway"}


def test_class_map_binds_to_snapshot(source_and_snapshot) -> None:
    """The frozen map is a partition of the committed catalog."""
    _, snapshot = source_and_snapshot
    names = tool_names(snapshot)
    assert WRITE_TOOLS <= names
    assert GENERATION_TOOLS <= names
    assert GATED_TOOLS == WRITE_TOOLS | GENERATION_TOOLS
    assert len(WRITE_TOOLS) == 29
    assert len(GENERATION_TOOLS) == 2
    assert READ_TOOLS_COUNT == len(names) - len(GATED_TOOLS) == 111
    # Everything not gated is a read; the gated set is exactly the
    # target release's non-read-only annotations.
    for name in names:
        expected = (
            "generation"
            if name in GENERATION_TOOLS
            else ("write" if name in WRITE_TOOLS else "read")
        )
        assert policy_class(name) == expected


def test_write_is_refused_while_the_switch_is_closed(
    clean_upstream_env, grafana_cli_factory
) -> None:
    grafana_cli_factory()
    server = build_server(command_args=[])

    async def scenario() -> None:
        async with Client(server) as client:
            # A write-class tool: refused with the actionable payload.
            result = await client.call_tool(
                "grafana_update_dashboard", {"uid": "abc", "dashboard": "{}"}
            )
            payload = result.structured_content or {}
            assert payload.get("error") == WRITES_DISABLED
            assert payload.get("write_class") == "write"
            assert "GRAFANA_MCP_ALLOW_WRITES" in payload.get("hint", "")
            assert "confirm=true" in payload.get("hint", "")
            # The child's own result shape never appears: nothing reached it.
            assert "saved" not in payload

            # A generation-class tool gates too.
            result = await client.call_tool("grafana_generate_deeplink", {"uid": "abc"})
            payload = result.structured_content or {}
            assert payload.get("error") == WRITES_DISABLED
            assert payload.get("write_class") == "generation"

            # A read runs directly even with the switch closed.
            result = await client.call_tool("grafana_search_dashboards", {"query": "x"})
            assert result.is_error is False
            assert "dashboards" in (result.structured_content or {})

    asyncio.run(scenario())


def test_write_passes_with_explicit_confirmation(
    clean_upstream_env, grafana_cli_factory, monkeypatch
) -> None:
    grafana_cli_factory()
    monkeypatch.setenv("GRAFANA_MCP_ALLOW_WRITES", "1")
    server = build_server(command_args=[])

    async def scenario() -> None:
        async with Client(server) as client:
            # The fixture's create_folder takes exactly `title`: a forwarded
            # `confirm` would fail schema validation, so success proves the
            # parameter was stripped before dispatch.
            result = await client.call_tool(
                "grafana_create_folder",
                {"title": "team-x", "confirm": True},
                meta=APPROVED,
            )
            assert result.is_error is False
            assert result.structured_content == {
                "folder": "team-x",
                "created": True,
            }
            result = await client.call_tool(
                "grafana_update_dashboard",
                {"uid": "abc", "dashboard": "{}", "confirm": True},
                meta=APPROVED,
            )
            assert result.is_error is False
            assert result.structured_content == {"saved": True, "uid": "abc"}

    asyncio.run(scenario())


def test_write_without_confirmation_never_reaches_the_child(
    clean_upstream_env, grafana_cli_factory, monkeypatch
) -> None:
    grafana_cli_factory()
    monkeypatch.setenv("GRAFANA_MCP_ALLOW_WRITES", "1")
    server = build_server(command_args=[])

    async def scenario() -> None:
        async with Client(server) as client:
            result = await client.call_tool(
                "grafana_update_dashboard", {"uid": "abc", "dashboard": "{}"}
            )
            # Either a confirmation refusal or an elicitation round trip:
            # never the child's success shape.
            payload = result.structured_content or {}
            assert "saved" not in payload
            if "cancelled" in payload:
                assert payload["operation"] == "grafana_update_dashboard"
                assert "confirm=true" in payload.get("reason", "")

    asyncio.run(scenario())


def test_gated_tools_list_a_confirm_parameter(
    clean_upstream_env, grafana_cli_factory
) -> None:
    grafana_cli_factory()
    server = build_server(command_args=[])

    async def scenario() -> None:
        async with Client(server) as client:
            schemas = {}
            for tool in await client.list_tools():
                schema = (
                    getattr(tool, "input_schema", None)
                    or getattr(tool, "inputSchema", None)
                    or {}
                )
                schemas[tool.name] = schema
            gated = schemas["grafana_update_dashboard"]["properties"].get("confirm")
            assert gated is not None
            assert gated["type"] == "boolean"
            assert "confirm" not in schemas["grafana_search_dashboards"]["properties"]
            assert (
                "confirm" not in schemas["grafana_get_dashboard_by_uid"]["properties"]
            )
            # A stray confirm on a read is stripped; the read runs.
            result = await client.call_tool(
                "grafana_search_dashboards", {"query": "x", "confirm": True}
            )
            assert result.is_error is False
            assert "dashboards" in (result.structured_content or {})

    asyncio.run(scenario())
