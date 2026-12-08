"""Write governance for the proxied Grafana surface (CONN-GRAFANA-MCP-R005).

The upstream annotates its catalog: 111 of the 142 target-release tools are
read-only. Every tool the upstream does not annotate read-only is
write-capable and gates here, in two policy classes:

- ``write``: tools that change Grafana state (dashboard, alert, incident,
  annotation, datasource, notebook, plugin and evaluation management, the
  raw API passthrough and the query tools the upstream itself suppresses
  under write suppression).
- ``generation``: tools that produce an artifact or run a query tool's
  result through the interactive app renderer.

The gate is a per-call decision over two inputs: the operator switch
(``GRAFANA_MCP_ALLOW_WRITES``, read by the declaration module and injected
here as a :class:`Gate`) and the caller's explicit confirmation. With the
switch closed every gated call is refused with an actionable payload. With
the switch open, a gated call needs ``confirm=true`` on the very call or an
accepted elicitation; the confirmation helpers come from the SDK. The
``confirm`` parameter is injected into gated schemas at list time and
stripped from every proxied call, so the child never sees it.

The class map is frozen data keyed by upstream tool name. The subset test
binds it to the committed snapshot; a catalog change fails the drift gates
before this map can silently fall behind.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Any

from fastmcp.server.middleware import Middleware
from fastmcp.tools import ToolResult
from mcp.types import InputRequiredResult, TextContent
from scion_sdk.mcp.confirmation import confirmation_refusal, ctx_confirm_destructive

__all__ = [
    "CONFIRM_PARAMETER",
    "CONFIRM_SCHEMA",
    "GENERATION_TOOLS",
    "GATED_TOOLS",
    "Gate",
    "GrafanaGovernance",
    "NAMESPACE",
    "READ_TOOLS_COUNT",
    "WRITE_TOOLS",
    "WRITES_DISABLED",
    "policy_class",
    "writes_disabled_payload",
]

_audit = logging.getLogger("grafana_mcp.governance")

#: The served namespace; the registry prefixes proxied names with it.
NAMESPACE = "grafana"

#: The prefix every proxied served name carries.
PREFIX = f"{NAMESPACE}_"

#: The explicit-confirmation parameter the gate reads and strips.
CONFIRM_PARAMETER = "confirm"

#: The schema the gate injects into a gated tool's listed parameters.
CONFIRM_SCHEMA: dict[str, Any] = {
    "type": "boolean",
    "description": (
        "Set to true to confirm this write-capable call. The connector "
        "refuses the call without an explicit confirmation while the "
        "operator write switch is open."
    ),
}

#: Refusal code for a gated call under a closed operator switch.
WRITES_DISABLED = "GRAFANA_WRITES_DISABLED"

#: Tools that generate an artifact or render a result through the app.
GENERATION_TOOLS = frozenset(
    {
        "generate_deeplink",
        "render_grafana_app",
    }
)

#: Tools that change Grafana state or run a mutating query. The set is the
#: target release's non-read-only catalog minus the generation tools: the
#: upstream's own write-suppressed set plus the five evaluation-management
#: tools and the raw API passthrough (evidence in the spec research). The
#: three read-only evaluation tools (agent catalog, conversations,
#: generations) stay in the read class despite their ``manage_`` names.
WRITE_TOOLS = frozenset(
    {
        "add_activity_to_incident",
        "agento11y_manage_eval_collections",
        "agento11y_manage_eval_rules",
        "agento11y_manage_evaluators",
        "agento11y_manage_experiments",
        "agento11y_manage_test_suites",
        "alerting_routing_write",
        "alerting_rules_write",
        "alerting_silences_write",
        "ask_assistant",
        "create_annotation",
        "create_datasource",
        "create_folder",
        "create_incident",
        "create_notebook",
        "create_snapshot",
        "delete_annotation",
        "delete_notebook",
        "delete_snapshot",
        "grafana_api_request",
        "install_plugin",
        "query_influxdb",
        "query_sql",
        "update_alert_group",
        "update_annotation",
        "update_dashboard",
        "update_datasource",
        "update_incident",
        "update_notebook",
    }
)

#: Every gated tool: write plus generation classes.
GATED_TOOLS = WRITE_TOOLS | GENERATION_TOOLS

#: The read-only count of the target release, for the subset test's shape.
READ_TOOLS_COUNT = 111


def policy_class(upstream_name: str) -> str:
    """The policy class of one upstream tool name."""
    if upstream_name in GENERATION_TOOLS:
        return "generation"
    if upstream_name in WRITE_TOOLS:
        return "write"
    return "read"


def upstream_tool(served_name: str) -> str:
    """The upstream tool name behind a served namespaced name."""
    return served_name.removeprefix(PREFIX)


def writes_disabled_payload(operation: str, klass: str) -> dict[str, Any]:
    """The actionable refusal of a gated call under a closed switch."""
    return {
        "error": WRITES_DISABLED,
        "operation": operation,
        "write_class": klass,
        "hint": (
            "Writes are closed on this connector. The operator sets "
            "GRAFANA_MCP_ALLOW_WRITES=1 on the connector process and "
            "restarts it; then repeat the call with confirm=true."
        ),
    }


def _payload_result(payload: dict[str, Any]) -> ToolResult:
    """A refusal as a tool result: text block plus structured payload."""
    return ToolResult(
        content=[
            TextContent(
                type="text",
                text=json.dumps(payload, ensure_ascii=True, separators=(",", ":")),
            )
        ],
        structured_content=payload,
    )


@dataclass(frozen=True)
class _Gated:
    """The identity of one gated call under confirmation."""

    name: str
    klass: str


def _decision_result(decision: Any, ctx: Any, gated: _Gated) -> Any:
    """The refusal result of a confirmation decision, or None to proceed."""
    if isinstance(decision, InputRequiredResult):
        return decision
    if decision is not True:
        payload = confirmation_refusal(ctx, gated.name)
        payload["write_class"] = gated.klass
        _audit.info(
            "unconfirmed", extra={"tool": gated.name, "write_class": gated.klass}
        )
        return _payload_result(payload)
    return None


@dataclass(frozen=True)
class Gate:
    """The operator decision injected at build time."""

    allow_writes: bool


class GrafanaGovernance(Middleware):
    """Gate every write-capable proxied call; pass reads straight through."""

    def __init__(self, gate: Gate) -> None:
        self.gate = gate

    async def on_list_tools(self, context: Any, call_next: Any) -> Any:
        """Inject the confirmation parameter into gated tool schemas."""
        tools = await call_next(context)
        for tool in tools:
            name = getattr(tool, "name", "")
            if not name.startswith(PREFIX):
                continue
            if upstream_tool(name) not in GATED_TOOLS:
                continue
            parameters = getattr(tool, "parameters", None)
            if not isinstance(parameters, dict):
                continue
            properties = parameters.setdefault("properties", {})
            properties.setdefault(CONFIRM_PARAMETER, dict(CONFIRM_SCHEMA))
        return tools

    async def on_call_tool(self, context: Any, call_next: Any) -> Any:
        """Refuse or confirm every gated call; never forward ``confirm``."""
        name = context.message.name
        if not isinstance(name, str) or not name.startswith(PREFIX):
            return await call_next(context)
        klass = policy_class(upstream_tool(name))
        arguments = dict(context.message.arguments or {})
        confirm = arguments.pop(CONFIRM_PARAMETER, False) is True
        if klass == "read":
            # A stray confirm on a read is stripped, never forwarded.
            context.message.arguments = arguments
            return await call_next(context)
        if not self.gate.allow_writes:
            _audit.info(
                "refused",
                extra={
                    "tool": name,
                    "write_class": klass,
                    "reason": "writes_disabled",
                },
            )
            return _payload_result(writes_disabled_payload(name, klass))
        ctx = context.fastmcp_context
        decision = await ctx_confirm_destructive(
            ctx, name, confirmation_arguments=arguments, explicit_confirm=confirm
        )
        refusal = _decision_result(decision, ctx, _Gated(name, klass))
        if refusal is not None:
            return refusal
        context.message.arguments = arguments
        _audit.info("sent", extra={"tool": name, "write_class": klass})
        return await call_next(context)
