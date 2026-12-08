"""The connector-native tools of the Grafana connector.

One readiness probe that stays local: it checks the upstream binary on
PATH, the Grafana instance URL and the service-account token, so an agent
gets a deterministic answer before the first ``grafana_*`` call. It never
talks to Grafana itself: every Grafana interaction stays in the upstream.
The bounded TCP probe runs first; only a reachable URL earns the token
check, so a down instance never sees protocol traffic.

The environment reads stay in the package's declared configuration module
(``grafana_mcp.upstreams``); this module consumes them as functions.
"""

from __future__ import annotations

import shutil
import socket
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from grafana_mcp.upstreams import (
    GRAFANA_COMMAND,
    grafana_url,
    service_account_token,
    token_configured,
)

#: The bounded probe window for the TCP check.
PROBE_TIMEOUT_S = 2.0

#: The bounded window for the token validity check.
HTTP_TIMEOUT_S = 5.0

#: The Grafana API route the token check calls; 200 means the token works.
TOKEN_CHECK_PATH = "/api/user"


def _split_url(url: str) -> tuple[str, int, str] | None:
    """The host, port and base URL of a configured instance URL.

    A value without a scheme reads as ``http``; a bare host:port gets the
    scheme default. A malformed URL reports ``None``; the caller turns
    that into an actionable payload.
    """
    raw = url.strip()
    if not raw:
        return None
    if "://" not in raw:
        raw = f"http://{raw}"
    try:
        parts = urllib.parse.urlsplit(raw)
        port = parts.port
    except ValueError:
        return None
    scheme = parts.scheme
    hostname = parts.hostname
    if not hostname or scheme not in ("http", "https"):
        return None
    if port is None:
        port = 443 if scheme == "https" else 80
    return hostname, port, raw.rstrip("/")


def _socket_state(host: str, port: int) -> dict[str, Any]:
    """One bounded TCP probe of the instance; no protocol traffic."""
    try:
        with socket.create_connection((host, port), timeout=PROBE_TIMEOUT_S):
            return {"reachable": True, "error": None}
    except OSError as exc:
        return {"reachable": False, "error": str(exc)}


def _token_state(base_url: str, token: str) -> dict[str, Any]:
    """The token validity check against the instance's user route.

    A 401 or 403 means the token was rejected. Any other error leaves
    validity unknown; the token value never enters the payload.
    """

    def check() -> dict[str, Any]:
        request = urllib.request.Request(
            f"{base_url}{TOKEN_CHECK_PATH}",
            headers={
                "Authorization": f"Bearer {token}",
                "User-Agent": "grafana-mcp-connector/handshake",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=HTTP_TIMEOUT_S) as response:
                return {
                    "checked": True,
                    "valid": response.status == 200,
                    "error": None,
                }
        except urllib.error.HTTPError as exc:
            valid: bool | None = False if exc.code in (401, 403) else None
            return {
                "checked": True,
                "valid": valid,
                "error": f"HTTP {exc.code}",
            }
        except (urllib.error.URLError, OSError) as exc:
            return {"checked": False, "valid": None, "error": str(exc)}

    return check()


def register_grafana_tools(mcp: Any) -> None:
    """Register the connector-native tools."""

    # The namespace ``grafana`` owns the ``grafana_`` prefix, so the
    # connector-native tool carries no such prefix (UPSTREAM_TOOL_COLLISION).
    @mcp.tool(
        title="Grafana readiness",
        annotations={
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        tags={"grafana"},
    )
    async def handshake() -> dict[str, Any]:
        """Check the Grafana toolchain before the first grafana_* call.

        Reports whether the upstream binary is on PATH, whether the
        instance URL (``GRAFANA_URL``, default ``localhost:3000``) answers
        a bounded TCP probe, and whether the service-account token
        (``GRAFANA_MCP_API_KEY``) is valid against the instance. No API
        request is made while the instance is unreachable. A false report
        carries the hint that names the fix.
        """
        url = grafana_url()
        configured = token_configured()
        command_found = shutil.which(GRAFANA_COMMAND) is not None
        parts = _split_url(url)
        if parts is None:
            return {
                "upstream_command": GRAFANA_COMMAND,
                "command_found": command_found,
                "grafana_url": url,
                "url_reachable": False,
                "token_configured": configured,
                "token_valid": None,
                "ready": False,
                "hint": (
                    "GRAFANA_URL is not a valid http(s) URL; set it to the "
                    "instance base URL and call again."
                ),
            }
        host, port, base_url = parts
        socket_check = await _probe_socket(host, port)
        if not socket_check["reachable"]:
            return {
                "upstream_command": GRAFANA_COMMAND,
                "command_found": command_found,
                "grafana_url": url,
                "url_reachable": False,
                "token_configured": configured,
                "token_valid": None,
                "ready": False,
                "hint": (
                    f"The instance at {host}:{port} did not answer the bounded "
                    "probe; no API request was made. Check that Grafana runs "
                    "and that GRAFANA_URL points at it."
                ),
            }
        if not configured:
            return {
                "upstream_command": GRAFANA_COMMAND,
                "command_found": command_found,
                "grafana_url": url,
                "url_reachable": True,
                "token_configured": False,
                "token_valid": None,
                "ready": False,
                "hint": (
                    "The instance answers but no token is configured; set "
                    "GRAFANA_MCP_API_KEY to a Grafana service-account token "
                    "on the connector process."
                ),
            }
        token_check = await _probe_token(base_url, service_account_token())
        ready = command_found and token_check["valid"] is True
        hint: str | None = None
        if not command_found:
            hint = (
                f"The {GRAFANA_COMMAND} binary is not on the connector PATH; "
                "install the release binary before the first grafana_* call."
            )
        elif token_check["valid"] is False:
            hint = (
                "The instance rejected the configured token; rotate the "
                "service-account token and update GRAFANA_MCP_API_KEY."
            )
        elif token_check["valid"] is None:
            hint = (
                f"The token check did not complete ({token_check['error']}); "
                "the instance answered the probe but validity is unknown."
            )
        return {
            "upstream_command": GRAFANA_COMMAND,
            "command_found": command_found,
            "grafana_url": url,
            "url_reachable": True,
            "token_configured": True,
            "token_valid": token_check["valid"],
            "ready": ready,
            "hint": hint,
        }


async def _probe_socket(host: str, port: int) -> dict[str, Any]:
    """Run the bounded TCP probe off the event loop."""
    import asyncio

    return await asyncio.to_thread(_socket_state, host, port)


async def _probe_token(base_url: str, token: str) -> dict[str, Any]:
    """Run the bounded token check off the event loop."""
    import asyncio

    return await asyncio.to_thread(_token_state, base_url, token)
