"""CONN-GRAFANA-MCP-R003: readiness is answered locally.

The ``handshake`` tool reports binary presence, instance URL
reachability and token validity with actionable hints. It never raises,
and no HTTP request is made while the instance is unreachable.
"""

from __future__ import annotations

import asyncio
import http.server
import threading

import pytest
from fastmcp import Client

from grafana_mcp.mcp_server import build_server

pytestmark = pytest.mark.spec("CONN-GRAFANA-MCP-R003")

_TOKEN = "fixture-handshake-token"  # sanitizer:ignore - synthetic fixture token


def _closed_port() -> int:
    """A port on loopback nothing listens on."""
    import socket

    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


class _StubGrafana(http.server.BaseHTTPRequestHandler):
    """The instance stub: /api/user accepts exactly the fixture token."""

    def do_GET(self) -> None:  # noqa: N802 - stdlib handler naming
        if self.path == "/api/user":
            authorized = self.headers.get("Authorization") == f"Bearer {_TOKEN}"
            body = (
                b'{"login": "svc-grafana"}'
                if authorized
                else b'{"message": "unauthorized"}'
            )
            self.send_response(200 if authorized else 401)
        else:
            body = b"{}"
            self.send_response(404)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args) -> None:
        pass


@pytest.fixture
def stub_instance():
    """A loopback HTTP stub of the instance's user route."""
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _StubGrafana)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()
    thread.join(timeout=5)


def test_handshake_reports_a_missing_binary(
    clean_upstream_env, monkeypatch, tmp_path
) -> None:
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.setenv("GRAFANA_URL", f"http://127.0.0.1:{_closed_port()}")
    server = build_server(command_args=[])

    async def scenario() -> None:
        async with Client(server) as client:
            # The tool answers locally and never raises.
            result = await client.call_tool("handshake", {})
            payload = result.structured_content
            assert payload["command_found"] is False
            assert payload["url_reachable"] is False
            assert payload["ready"] is False
            assert payload["hint"]

    asyncio.run(scenario())


def test_handshake_makes_no_request_while_the_instance_is_down(
    clean_upstream_env, grafana_cli_factory, monkeypatch
) -> None:
    grafana_cli_factory()
    monkeypatch.setenv("GRAFANA_URL", f"http://127.0.0.1:{_closed_port()}")
    monkeypatch.setenv("GRAFANA_MCP_API_KEY", _TOKEN)

    def boom(*args, **kwargs):
        raise AssertionError("the HTTP layer ran while the instance was down")

    monkeypatch.setattr("urllib.request.urlopen", boom)
    server = build_server(command_args=[])

    async def scenario() -> None:
        async with Client(server) as client:
            result = await client.call_tool("handshake", {})
            payload = result.structured_content
            assert payload["url_reachable"] is False
            assert payload["token_valid"] is None
            assert "no API request was made" in payload["hint"]

    asyncio.run(scenario())


def test_handshake_reports_token_state(
    clean_upstream_env, grafana_cli_factory, monkeypatch, stub_instance
) -> None:
    grafana_cli_factory()
    monkeypatch.setenv("GRAFANA_URL", stub_instance)
    server = build_server(command_args=[])

    async def scenario() -> None:
        async with Client(server) as client:
            # A valid token: the check reports valid and the tool is ready.
            monkeypatch.setenv("GRAFANA_MCP_API_KEY", _TOKEN)
            payload = (await client.call_tool("handshake", {})).structured_content
            assert payload["url_reachable"] is True
            assert payload["token_configured"] is True
            assert payload["token_valid"] is True
            assert payload["command_found"] is True
            assert payload["ready"] is True
            assert payload["hint"] is None

            # A rejected token: invalid, with the rotation hint.
            monkeypatch.setenv("GRAFANA_MCP_API_KEY", "wrong-token")
            payload = (await client.call_tool("handshake", {})).structured_content
            assert payload["token_valid"] is False
            assert payload["ready"] is False
            assert "rotate" in payload["hint"].lower()

            # No token: the state reports unset, never a protocol failure.
            monkeypatch.delenv("GRAFANA_MCP_API_KEY")
            payload = (await client.call_tool("handshake", {})).structured_content
            assert payload["token_configured"] is False
            assert payload["token_valid"] is None
            assert "GRAFANA_MCP_API_KEY" in payload["hint"]

    asyncio.run(scenario())
