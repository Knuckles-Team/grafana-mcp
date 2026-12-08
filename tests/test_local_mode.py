"""CONN-GRAFANA-MCP-R007: an absent upstream degrades, the server stays up.

A binary missing from the PATH marks the upstream ``unavailable`` with
the SDK's spawn refusal code; the registry tools, the native tool and
the content keep serving.
"""

from __future__ import annotations

import asyncio
import dataclasses

import pytest
from fastmcp import Client
from scion_sdk.mcp.upstreams import SandboxRoots, UpstreamDecl
from scion_sdk.mcp.upstreams.model import UPSTREAM_SPAWN_FAILED

import grafana_mcp
from grafana_mcp.mcp_server import build_server

pytestmark = pytest.mark.spec("CONN-GRAFANA-MCP-R007")


def _declare_absent(monkeypatch) -> None:
    """Serve the connector with an upstream command the host lacks."""
    decl = UpstreamDecl(
        name="grafana",
        kind="stdio",
        command="mcp-grafana-absent",
        activation="active",
        on_drift="warn",
        env={"GRAFANA_SERVICE_ACCOUNT_TOKEN": "env://GRAFANA_MCP_API_KEY"},
        sandbox=SandboxRoots(read=(), write=(), read_flag="", write_flag=""),
    )
    monkeypatch.setattr(
        grafana_mcp,
        "connector",
        dataclasses.replace(grafana_mcp.connector, upstreams=(decl,)),
    )


def test_missing_binary_marks_upstream_unavailable(
    clean_upstream_env, monkeypatch, tmp_path
) -> None:
    _declare_absent(monkeypatch)
    # No upstream binary on the PATH: the probe must report not_found.
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.setenv("GRAFANA_URL", "http://127.0.0.1:1")
    server = build_server(command_args=[])

    async def scenario() -> None:
        async with Client(server) as client:
            tools = {tool.name for tool in await client.list_tools()}
            # No proxied tools, but the server surface stays up.
            assert "handshake" in tools
            assert not any(name.startswith("grafana_") for name in tools)
            # The registry reports the spawn failure with its refusal code.
            status = {
                entry["namespace"]: entry
                for entry in (
                    await client.call_tool("registry_status", {})
                ).structured_content["result"]
            }
            assert status["grafana"]["state"] == "unavailable"
            assert status["grafana"]["last_error_code"] == UPSTREAM_SPAWN_FAILED
            # The readiness probe still answers and reports the gap.
            handshake = await client.call_tool("handshake", {})
            assert handshake.structured_content["command_found"] is False
            # The content keeps serving: the packaged prompts are listed.
            prompts = {prompt.name for prompt in await client.list_prompts()}
            assert any(name.startswith("grafana-") for name in prompts)

    asyncio.run(scenario())
