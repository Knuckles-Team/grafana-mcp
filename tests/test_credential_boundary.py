"""CONN-GRAFANA-MCP-R004: the credential boundary is server-side.

The service-account token flows only from the connector process
environment through the declared secret reference. A literal env value
refuses at declaration time; no served tool schema names a credential
field; and the package imports no retired connector API.
"""

from __future__ import annotations

import ast
import asyncio
import re
from pathlib import Path

import pytest
from fastmcp import Client
from scion_sdk.credentials.resolver import EnvironmentCredentialResolver
from scion_sdk.mcp.upstreams import UpstreamDecl
from scion_sdk.mcp.upstreams.model import UPSTREAM_SECRET_LITERAL, UpstreamDeclError
from scion_sdk.mcp.upstreams.stdio import build_child_environment

from grafana_mcp.mcp_server import build_server
from grafana_mcp.upstreams import (
    CHILD_TOKEN_ENV,
    INHERIT_ENV_DEFAULT,
    TOKEN_ENV,
    UPSTREAMS,
)

pytestmark = pytest.mark.spec("CONN-GRAFANA-MCP-R004")

PACKAGE_ROOT = Path(__file__).resolve().parent.parent / "grafana_mcp"

#: Retired connector APIs a connector module must never import.
_RETIRED_IMPORTS = ("agent_utilities", "agent_utils")

_CREDENTIAL_FIELD = re.compile(
    r"token|api[_-]?key|apikey|password|secret|credential", re.IGNORECASE
)


def test_declaration_holds_a_reference_not_a_literal(
    clean_upstream_env, monkeypatch
) -> None:
    monkeypatch.setenv(TOKEN_ENV, "boundary-test-token")
    monkeypatch.setenv("GRAFANA_URL", "http://instance.example:3000")
    monkeypatch.setenv("GRAFANA_MCP_ALLOW_WRITES", "1")
    for decl in UPSTREAMS:
        for name, reference in decl.env.items():
            assert reference.startswith("env://"), f"{name} is not a reference"
    env = build_child_environment(
        UPSTREAMS[0],
        resolver=EnvironmentCredentialResolver(),
        inherited=INHERIT_ENV_DEFAULT.split(","),
    )
    # The child receives the token under the child's name, resolved from
    # the connector process environment.
    assert env[CHILD_TOKEN_ENV] == "boundary-test-token"
    # The whitelist carries the non-secret configuration only.
    assert env["GRAFANA_URL"] == "http://instance.example:3000"
    # The connector-side switch and the connector's token name never cross.
    assert TOKEN_ENV not in env
    assert "GRAFANA_MCP_ALLOW_WRITES" not in env


def test_literal_env_value_refuses() -> None:
    # The declaration refuses a literal at construction...
    from pydantic import ValidationError

    with pytest.raises(ValidationError) as excinfo:
        UpstreamDecl(
            name="grafana",
            kind="stdio",
            command="mcp-grafana",
            env={CHILD_TOKEN_ENV: "literal-value-not-a-reference"},
            sandbox=_empty_sandbox(),
        )
    assert "UPSTREAM_SECRET_LITERAL" in str(excinfo.value)

    # ...and the spawn-time builder refuses it too, naming the code and
    # never the value.
    from scion_sdk.mcp.upstreams.stdio import build_child_environment

    bypass = UpstreamDecl.model_construct(
        name="grafana",
        kind="stdio",
        command="mcp-grafana",
        env={CHILD_TOKEN_ENV: "literal-value-not-a-reference"},
        sandbox=_empty_sandbox(),
    )
    with pytest.raises(UpstreamDeclError) as excinfo:
        build_child_environment(
            bypass, resolver=EnvironmentCredentialResolver(), inherited=[]
        )
    assert excinfo.value.code == UPSTREAM_SECRET_LITERAL
    assert "literal-value-not-a-reference" not in str(excinfo.value)


def test_no_tool_schema_carries_a_credential_field(
    clean_upstream_env, grafana_cli_factory
) -> None:
    grafana_cli_factory()
    server = build_server(command_args=[])

    async def scenario() -> None:
        async with Client(server) as client:
            for tool in await client.list_tools():
                schema = (
                    getattr(tool, "input_schema", None)
                    or getattr(tool, "inputSchema", None)
                    or {}
                )
                properties = schema.get("properties") or {}
                for field in properties:
                    assert not _CREDENTIAL_FIELD.search(field), (
                        f"{tool.name} schema names credential field {field!r}"
                    )

    asyncio.run(scenario())


def test_package_imports_no_retired_connector_api() -> None:
    violations = []
    for path in sorted(PACKAGE_ROOT.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            names: list[str] = []
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            for name in names:
                if any(
                    name == retired or name.startswith(f"{retired}.")
                    for retired in _RETIRED_IMPORTS
                ):
                    violations.append(f"{path.relative_to(PACKAGE_ROOT)}:{name}")
    assert violations == []


def _empty_sandbox():
    from scion_sdk.mcp.upstreams import SandboxRoots

    return SandboxRoots(read=(), write=(), read_flag="", write_flag="")
