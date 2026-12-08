#!/usr/bin/env python
"""A fixture that stands in for the mcp-grafana upstream.

It serves an MCP surface over stdio with tools named after the real
upstream's, shaped like them: two reads, two writes and one generation
tool, plus one resource for the passthrough proof. Test knobs are
environment variables:

- ``GRAFANA_FIXTURE_VERSION``     the reported server version
- ``GRAFANA_FIXTURE_DIE``         ``1``: exit at once, before the handshake
- ``GRAFANA_FIXTURE_TOOL_DRIFT`` ``1``: give ``update_dashboard`` an extra
  parameter, so its schema fingerprint changes

The tests place one copy on the PATH under the name ``mcp-grafana``.
The tool names match the real catalog so the connector's write-governance
class map applies to the fixture surface unchanged.
"""

from __future__ import annotations

import os
import sys

from fastmcp import FastMCP


def main() -> int:
    if os.environ.get("GRAFANA_FIXTURE_DIE") == "1":
        print(
            "mcp-grafana: fixture dies before the handshake",
            file=sys.stderr,
        )
        return 1

    mcp = FastMCP(
        "grafana",
        version=os.environ.get("GRAFANA_FIXTURE_VERSION", "2.5.0-fixture"),
    )

    drift = os.environ.get("GRAFANA_FIXTURE_TOOL_DRIFT") == "1"

    if drift:

        @mcp.tool(
            annotations={
                "readOnlyHint": False,
                "destructiveHint": True,
                "idempotentHint": False,
                "openWorldHint": True,
            }
        )
        async def update_dashboard(
            uid: str, dashboard: str, force: bool = False
        ) -> dict:
            """Update a dashboard's JSON (drifted input schema)."""
            return {"saved": True, "uid": uid, "force": force}

    else:

        @mcp.tool(
            annotations={
                "readOnlyHint": False,
                "destructiveHint": True,
                "idempotentHint": False,
                "openWorldHint": True,
            }
        )
        async def update_dashboard(uid: str, dashboard: str) -> dict:
            """Update a dashboard's JSON in the instance."""
            return {"saved": True, "uid": uid}

    @mcp.tool(
        annotations={
            "readOnlyHint": False,
            "destructiveHint": True,
            "idempotentHint": False,
            "openWorldHint": True,
        }
    )
    async def create_folder(title: str) -> dict:
        """Create a dashboard folder in the instance."""
        return {"folder": title, "created": True}

    @mcp.tool(
        annotations={
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        }
    )
    async def search_dashboards(query: str = "") -> dict:
        """Search dashboards by title or tag."""
        return {"dashboards": [{"uid": "abc123", "title": query or "all"}]}

    @mcp.tool(
        annotations={
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        }
    )
    async def get_dashboard_by_uid(uid: str) -> dict:
        """Fetch one dashboard's JSON by its UID."""
        return {"uid": uid, "title": "fixture", "panels": []}

    @mcp.tool(
        annotations={
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        }
    )
    async def generate_deeplink(uid: str) -> dict:
        """Build a deep-link URL for one dashboard."""
        return {"url": f"http://localhost:3000/d/{uid}"}

    @mcp.resource("fixture://catalog")
    def catalog() -> str:
        """The fixture's catalog listing, for the resource passthrough proof."""
        return "search_dashboards,get_dashboard_by_uid,update_dashboard"

    mcp.run(transport="stdio")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
