"""The Grafana upstream declaration (CONN-GRAFANA-MCP-R001).

One declared upstream: the first-party ``mcp-grafana`` MCP server, reached
as a pooled stdio child. The SDK owns the registry, the pool and the
health; this module adds data only.

The child gets a clean environment: only the names whitelisted in
``SCION_UPSTREAMS_INHERIT_ENV`` plus declared ``env`` references. The
service-account token crosses that boundary as a secret reference resolved
server-side; the instance URL crosses it through the whitelist named in
``INHERIT_ENV_DEFAULT`` (the operator sets the values on the connector
process; see ``docs/usage.md``). The upstream's anonymous usage statistics
are opted out on the command line, so the child never reports silently.

This module is the package's declared configuration module: the
environment reads live here and only here (env-sprawl).
"""

from __future__ import annotations

import os

from scion_sdk.mcp.upstreams import SandboxRoots, UpstreamDecl

__all__ = [
    "ENABLED_CATEGORIES",
    "GRAFANA_COMMAND",
    "GRAFANA_URL_ENV",
    "INHERIT_ENV_DEFAULT",
    "INHERIT_ENV_SETTING",
    "TOKEN_ENV",
    "UPSTREAM_NAME",
    "UPSTREAMS",
    "WRITES_SWITCH_ENV",
    "build_upstreams",
    "grafana_url",
    "service_account_token",
    "token_configured",
    "writes_allowed",
]

#: The declared upstream: its name and namespace.
UPSTREAM_NAME = "grafana"

#: The upstream binary on the operator's PATH.
GRAFANA_COMMAND = "mcp-grafana"

#: The SDK setting that whitelists the child environment names.
INHERIT_ENV_SETTING = "SCION_UPSTREAMS_INHERIT_ENV"

#: The starting whitelist: the SDK basics plus the instance URL. The token
#: never travels the whitelist; it crosses as a declared secret reference.
INHERIT_ENV_DEFAULT = "PATH,HOME,LANG,GRAFANA_URL"

#: The connector-process environment name holding the service-account token.
TOKEN_ENV = "GRAFANA_MCP_API_KEY"

#: The child environment name the upstream reads the token from.
CHILD_TOKEN_ENV = "GRAFANA_SERVICE_ACCOUNT_TOKEN"

#: The connector-process environment name holding the instance URL.
GRAFANA_URL_ENV = "GRAFANA_URL"

#: The connector-process switch that opens the write gate (R005). It is a
#: connector-side decision; the child never sees it.
WRITES_SWITCH_ENV = "GRAFANA_MCP_ALLOW_WRITES"

#: The instance URL default, matching the upstream's own default host.
DEFAULT_GRAFANA_URL = "http://localhost:3000"

#: Every tool category of the target release. The declaration enables all of
#: them: the served surface is the full catalog, not the flag-default subset.
ENABLED_CATEGORIES: tuple[str, ...] = (
    "admin",
    "agento11y",
    "alerting",
    "annotations",
    "api",
    "asserts",
    "assistant",
    "azuremonitor",
    "cloudlogging",
    "cloudwatch",
    "config",
    "dashboard",
    "datasource",
    "dbo11y",
    "docs",
    "dsquery",
    "elasticsearch",
    "examples",
    "folder",
    "graphite",
    "incident",
    "influxdb",
    "loki",
    "navigation",
    "notebooks",
    "oncall",
    "plugin",
    "prometheus",
    "provisioning",
    "pyroscope",
    "quickwit",
    "rendering",
    "runpanelquery",
    "search",
    "snapshot",
    "sql",
    "tempo",
    "user",
    "xray",
)


def grafana_url() -> str:
    """The instance URL set on this process (default ``localhost:3000``)."""
    return os.environ.get(GRAFANA_URL_ENV, DEFAULT_GRAFANA_URL)


def token_configured() -> bool:
    """Whether the connector process carries the service-account token."""
    return bool(os.environ.get(TOKEN_ENV, ""))


def service_account_token() -> str:
    """The configured service-account token (empty when unset).

    The value serves the readiness probe's token check only; it never
    enters a tool argument, a schema, a payload or a log line.
    """
    return os.environ.get(TOKEN_ENV, "")


def writes_allowed() -> bool:
    """Whether the operator switch opens the write gate (default closed).

    Only the exact value ``1`` opens it; any other value or absence keeps
    every write-capable tool refused (R005).
    """
    return os.environ.get(WRITES_SWITCH_ENV, "") == "1"


def build_upstreams() -> tuple[UpstreamDecl, ...]:
    """The one declaration the connector serves.

    The sandbox is an explicit empty grant: both root tuples are empty,
    which the SDK treats as an explicit deny, so no root flag is ever
    passed. The upstream carries no filesystem root flags at all; the flag
    names stay empty for the SDK's declaration shape. Activation is
    ``active``: the proxied catalog carries no activation pressure, so the
    namespace is visible from the first list. The ``--usage-stats``
    argument opts the child out of anonymous reporting on the command
    line, overriding the upstream's default-on behaviour.
    """
    return (
        UpstreamDecl(
            name=UPSTREAM_NAME,
            kind="stdio",
            command=GRAFANA_COMMAND,
            args=(
                "--enabled-tools",
                ",".join(ENABLED_CATEGORIES),
                "--usage-stats=disabled",
            ),
            activation="active",
            on_drift="warn",
            env={CHILD_TOKEN_ENV: f"env://{TOKEN_ENV}"},
            sandbox=SandboxRoots(
                read=(),
                write=(),
                read_flag="",
                write_flag="",
            ),
        ),
    )


#: The declarations the connector serves.
UPSTREAMS: tuple[UpstreamDecl, ...] = build_upstreams()
