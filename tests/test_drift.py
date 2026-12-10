"""CONN-GRAFANA-MCP-R006: a drifted upstream reports ``drifted``.

The declaration pins ``expected_fingerprint``; a listing whose tools do
not match the pin reports the namespace ``drifted`` under the
``on_drift: warn`` policy, while the rest of the server keeps serving.
"""

from __future__ import annotations

import asyncio
import dataclasses

import pytest
from fastmcp import Client
from scion_sdk.mcp.upstreams import SandboxRoots, UpstreamDecl

import grafana_mcp
from grafana_mcp.mcp_server import build_server

pytestmark = pytest.mark.spec("CONN-GRAFANA-MCP-R006")


def _declare_pinned(monkeypatch) -> None:
    """The fixture upstream against a fingerprint it cannot match."""
    decl = UpstreamDecl(
        name="grafana",
        kind="stdio",
        command="mcp-grafana",
        activation="active",
        on_drift="warn",
        expected_fingerprint="0" * 64,
        sandbox=SandboxRoots(read=(), write=(), read_flag="", write_flag=""),
    )
    monkeypatch.setattr(
        grafana_mcp,
        "connector",
        dataclasses.replace(grafana_mcp.connector, upstreams=(decl,)),
    )


def test_drifted_upstream_reports_drifted(
    clean_upstream_env, grafana_cli_factory, monkeypatch
) -> None:
    grafana_cli_factory()
    _declare_pinned(monkeypatch)
    server = build_server(command_args=[])

    async def scenario() -> None:
        async with Client(server) as client:
            await client.list_tools()
            status = {
                entry["namespace"]: entry
                for entry in (
                    await client.call_tool("registry_status", {})
                ).structured_content["result"]
            }
            assert status["grafana"]["state"] == "Degraded"
            assert status["grafana"]["reason"] == "drifted"
            # The connector surface stays up alongside the drifted upstream.
            tools = {tool.name for tool in await client.list_tools()}
            assert "handshake" in tools

    asyncio.run(scenario())
