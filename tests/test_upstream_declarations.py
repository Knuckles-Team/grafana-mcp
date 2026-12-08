"""CONN-GRAFANA-MCP-R001: the upstream declaration is data only."""

from __future__ import annotations

import pytest

from grafana_mcp.upstreams import (
    CHILD_TOKEN_ENV,
    ENABLED_CATEGORIES,
    GRAFANA_COMMAND,
    INHERIT_ENV_DEFAULT,
    INHERIT_ENV_SETTING,
    TOKEN_ENV,
    UPSTREAM_NAME,
    UPSTREAMS,
    build_upstreams,
)

pytestmark = pytest.mark.spec("CONN-GRAFANA-MCP-R001")


def test_single_stdio_declaration() -> None:
    assert len(UPSTREAMS) == 1
    decl = UPSTREAMS[0]
    assert decl.name == UPSTREAM_NAME == "grafana"
    assert decl.effective_namespace == "grafana"
    assert decl.kind == "stdio"
    assert decl.command == GRAFANA_COMMAND == "mcp-grafana"
    # The declaration's own arguments: the full-catalog enablement pair
    # plus the usage-statistics opt-out.
    assert decl.args[0] == "--enabled-tools"
    assert decl.args[1].split(",") == list(ENABLED_CATEGORIES)
    assert len(ENABLED_CATEGORIES) == 39
    assert "--usage-stats=disabled" in decl.args
    # One secret reference and no literal: the token crosses the boundary
    # as a server-side reference under the child's own name.
    assert decl.env == {CHILD_TOKEN_ENV: f"env://{TOKEN_ENV}"}
    assert CHILD_TOKEN_ENV == "GRAFANA_SERVICE_ACCOUNT_TOKEN"
    assert TOKEN_ENV == "GRAFANA_MCP_API_KEY"
    # An explicit empty sandbox grant: no root flag is ever passed.
    assert decl.sandbox is not None
    assert decl.sandbox.read == () and decl.sandbox.write == ()
    assert decl.sandbox.read_flag == "" and decl.sandbox.write_flag == ""
    # The proxied catalog carries no activation pressure.
    assert decl.activation == "active"
    assert decl.on_drift == "warn"
    # The declaration module is pure data: rebuilding returns the same shape.
    assert build_upstreams() == UPSTREAMS


def test_inherit_env_default_carries_url_and_basics() -> None:
    assert INHERIT_ENV_SETTING == "SCION_UPSTREAMS_INHERIT_ENV"
    names = set(INHERIT_ENV_DEFAULT.split(","))
    assert names == {"PATH", "HOME", "LANG", "GRAFANA_URL"}
    # The token never travels the whitelist; only the reference does.
    assert TOKEN_ENV not in names
    assert CHILD_TOKEN_ENV not in names
    # The child's name and the connector's name differ on purpose.
    assert CHILD_TOKEN_ENV != TOKEN_ENV
