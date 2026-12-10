"""CONN-GRAFANA-MCP-R002: the initial list holds the full proxied surface.

The upstream starts active: the first list already carries every
proxied tool as ``grafana_<tool>`` with its upstream metadata and
namespace tag, alongside the registry tools and the native tool. The
declaration enables all 39 catalog categories; upstream resources pass
through unmodified.
"""

from __future__ import annotations

import asyncio

import pytest
from fastmcp import Client
from scion_sdk.mcp.upstreams.activation import REGISTRY_TOOL_NAMES

from grafana_mcp.mcp_server import build_server
from grafana_mcp.upstreams import ENABLED_CATEGORIES

pytestmark = pytest.mark.spec("CONN-GRAFANA-MCP-R002")

# The fixture upstream serves exactly these tools, namespaced by app.
FIXTURE_TOOLS = (
    "search_dashboards",
    "get_dashboard_by_uid",
    "update_dashboard",
    "create_folder",
    "generate_deeplink",
)


def test_initial_list_is_full_surface(
    clean_upstream_env, grafana_cli_factory, monkeypatch
) -> None:
    grafana_cli_factory()
    server = build_server(command_args=[])

    async def scenario() -> None:
        async with Client(server) as client:
            tools = {tool.name for tool in await client.list_tools()}
            assert tools == (
                set(REGISTRY_TOOL_NAMES)
                | {"handshake"}
                | {f"grafana_{name}" for name in FIXTURE_TOOLS}
            )
            assert len(tools) == 10
            # The active upstream started as a stdio child.
            status = {
                entry["namespace"]: entry
                for entry in (
                    await client.call_tool("registry_status", {})
                ).structured_content["result"]
            }
            assert status["grafana"]["state"] == "Ready"
            assert status["grafana"]["tool_count"] == len(FIXTURE_TOOLS)

    asyncio.run(scenario())


def test_proxied_tools_carry_upstream_metadata(
    clean_upstream_env, grafana_cli_factory, monkeypatch
) -> None:
    grafana_cli_factory()
    server = build_server(command_args=[])

    async def scenario() -> None:
        async with Client(server) as client:
            proxied = [
                tool
                for tool in await client.list_tools()
                if tool.name.startswith("grafana_")
            ]
            assert len(proxied) == len(FIXTURE_TOOLS)
            for tool in proxied:
                tags = (tool.meta.get("fastmcp") or {}).get("tags") or ()
                assert "ns:grafana" in tags
                assert tool.meta.get("scion/upstream") == {
                    "namespace": "grafana",
                    "upstream": "grafana",
                }

    asyncio.run(scenario())
    # The declaration enables every catalog category: the served surface
    # is the full catalog, not the flag-default subset.
    assert len(ENABLED_CATEGORIES) == 39


def test_upstream_resource_passes_through(
    clean_upstream_env, grafana_cli_factory, monkeypatch
) -> None:
    grafana_cli_factory()
    server = build_server(command_args=[])

    async def scenario() -> None:
        async with Client(server) as client:
            uris = {str(resource.uri) for resource in await client.list_resources()}
            # The registry namespaces the upstream resource URI; the content
            # passes through unmodified.
            assert "fixture://grafana/catalog" in uris
            contents = await client.read_resource("fixture://grafana/catalog")
            if isinstance(contents, list):
                text = "".join(getattr(item, "text", "") for item in contents)
            else:
                text = getattr(contents, "text", str(contents))
            assert text == "search_dashboards,get_dashboard_by_uid,update_dashboard"

    asyncio.run(scenario())
