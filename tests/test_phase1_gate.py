"""CONN-GRAFANA-MCP-R008: the phase-1 gate proves the connector end to end.

Against the fixture upstream: the full namespaced surface lists, a read
passes through unaltered, a write passes only with the operator switch
open and an explicit confirmation, ``handshake`` answers locally and the
registry reports ready.
"""

from __future__ import annotations

import asyncio

import pytest
from fastmcp import Client
from scion_sdk.mcp.call_context import APPROVAL_META_KEY
from scion_sdk.mcp.upstreams.activation import REGISTRY_TOOL_NAMES

from grafana_mcp.mcp_server import build_server

pytestmark = pytest.mark.spec("CONN-GRAFANA-MCP-R008")

# The fixture upstream serves exactly these tools, namespaced by app.
FIXTURE_TOOLS = (
    "search_dashboards",
    "get_dashboard_by_uid",
    "update_dashboard",
    "create_folder",
    "generate_deeplink",
)


def test_phase1_gate(clean_upstream_env, grafana_cli_factory, monkeypatch) -> None:
    grafana_cli_factory()

    async def scenario() -> None:
        # The switch starts closed: the gate refuses every write.
        server = build_server(command_args=[])
        async with Client(server) as client:
            tools = {tool.name for tool in await client.list_tools()}
            assert tools == (
                set(REGISTRY_TOOL_NAMES)
                | {"handshake"}
                | {f"grafana_{name}" for name in FIXTURE_TOOLS}
            )
            refused = await client.call_tool(
                "grafana_update_dashboard", {"uid": "abc", "dashboard": "{}"}
            )
            assert (refused.structured_content or {}).get("error") == (
                "GRAFANA_WRITES_DISABLED"
            )

        # The operator opens the switch and restarts.
        monkeypatch.setenv("GRAFANA_MCP_ALLOW_WRITES", "1")
        server = build_server(command_args=[])
        async with Client(server) as client:
            # A read passes through the proxy unaltered.
            read = await client.call_tool(
                "grafana_get_dashboard_by_uid", {"uid": "abc"}
            )
            assert read.is_error is False
            assert read.structured_content == {
                "uid": "abc",
                "title": "fixture",
                "panels": [],
            }

            # A write passes only with the explicit confirmation.
            write = await client.call_tool(
                "grafana_create_folder",
                {"title": "team-x", "confirm": True},
                meta={APPROVAL_META_KEY: "approved-by-gateway"},
            )
            assert write.is_error is False
            assert write.structured_content == {"folder": "team-x", "created": True}

            # The native readiness tool answers locally.
            handshake = await client.call_tool("handshake", {})
            assert handshake.structured_content["command_found"] is True

            # The registry reports the active upstream ready.
            status = {
                entry["namespace"]: entry
                for entry in (
                    await client.call_tool("registry_status", {})
                ).structured_content["result"]
            }
            assert status["grafana"]["state"] == "Ready"
            assert status["grafana"]["tool_count"] == len(FIXTURE_TOOLS)

    asyncio.run(scenario())
