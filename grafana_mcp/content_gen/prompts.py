"""Render the Grafana prompt packs.

A pure function to JSON text, one prompt per functionality. Each prompt
tells the model that the ``grafana`` namespace is active by default,
activating it first only under lazy activation, and names only tools
the snapshot lists. Write-capable tools carry the confirmation contract.
"""

from __future__ import annotations

import json
from collections.abc import Mapping

from grafana_mcp.content_gen.errors import (
    CONTENT_PROMPT_TOOL_UNKNOWN,
    ContentError,
)
from grafana_mcp.content_gen.sources import (
    GrafanaSource,
    ToolSnapshot,
    skill_name,
    tool_names,
)


def _check_tools(app: str, tools, snapshot: ToolSnapshot) -> None:
    known = tool_names(snapshot)
    for tool in tools:
        if tool not in known:
            raise ContentError(
                CONTENT_PROMPT_TOOL_UNKNOWN,
                f"{app}: functionality names tool {tool!r} not in the snapshot",
            )


def _step_text(app: str, index: int, step) -> str:
    text = f"({index}) {step.do}"
    if step.tool:
        text += f" Call `{app}_{step.tool}`."
    if step.check:
        text += f" Check: {step.check}"
    return text


from grafana_mcp.governance import GATED_TOOLS

#: Tools that run code, raw requests or arbitrary queries against the instance.
_RUNS_COMMANDS = frozenset(
    {"grafana_api_request", "install_plugin", "query_influxdb", "query_sql"}
)


def _approval_paragraph(app: str, tools, reads: str) -> str:
    """What a prompt changes, what it shows first and what waits for approval.

    The gated tools are the connector's own gate (``GATED_TOOLS``), so the text
    and the served confirmation can never name different tools.
    """
    gated = sorted(t for t in tools if t.removeprefix(f"{app}_") in GATED_TOOLS)
    head = "Changes and approval:"
    if not gated:
        return (
            f"{head} {reads} It only reads Grafana data and changes nothing in "
            "Grafana; it sends, publishes, deletes, pays and runs nothing."
        )
    kinds: dict[str, list[str]] = {"s": [], "o": [], "x": []}
    for tool in gated:
        bare = tool.removeprefix(f"{app}_")
        key = "o" if bare.startswith("delete_") else "x" if bare in _RUNS_COMMANDS else "s"
        kinds[key].append(f"`{tool}`")
    phrases = {
        "s": "sending or publishing to other people, or writing a record in a business system",
        "o": "overwriting or deleting existing data",
        "x": "running code, raw requests or arbitrary queries",
    }
    waits = "; ".join(
        f"{phrases[k]} ({', '.join(v)})" for k, v in kinds.items() if v
    )
    return (
        f"{head} {reads} Before any of these it shows the person what will happen "
        f"(the target, the content and the effect) and waits for their approval: "
        f"{waits}. Sending, publishing, deleting, paying and running commands "
        "never proceed without it."
    )

_READS = "It reads Grafana data (dashboards, metrics, logs, traces, alerts and incidents)."

#: Rules every functionality agent holds.
_FUNCTION_NEVER = (
    "pass a credential as a tool argument",
    "retry past a refusal",
    "call a write-capable tool without the operator's approval",
)


def _prompt(
    source: GrafanaSource, functionality, snapshot: ToolSnapshot
) -> dict[str, object]:
    app = source.app
    namespaced = [f"{app}_{tool}" for tool in functionality.tools]
    directive = (
        f"Use only the {app} upstream of the grafana-mcp connector. "
        f"The namespace `{app}` is active by default; if the operator set "
        f"lazy activation, activate it with registry_activate first. Every "
        f"tool below is namespaced {app}_<tool>. Call `handshake` first and "
        f"stop with a recovery report when it is not ready. Write-capable "
        f"tools refuse without confirm=true while the operator write switch "
        f"is open, and refuse outright while it is closed; report a refusal "
        f"and never retry past it. "
    )
    if functionality.use_when:
        directive += f"Use this when: {functionality.use_when} "
    if functionality.not_for:
        directive += f"Do not use it for: {functionality.not_for} "
    if namespaced:
        directive += "Tools: " + ", ".join(f"`{name}`" for name in namespaced) + ". "
    if functionality.steps:
        directive += (
            "Steps, each with one objective and a check you must pass before "
            "the next: "
            + " ".join(
                _step_text(app, index, step)
                for index, step in enumerate(functionality.steps, 1)
            )
            + " "
        )
    directive += (
        "On failure follow the recovery table of the skill "
        f"`{skill_name(app, functionality.name)}`; report a refusal payload when a tool "
        "refuses and never retry past a refusal. "
        + _approval_paragraph(app, namespaced, _READS)
    )
    return {
        "task": f"{app}-{functionality.name}",
        "type": "prompt",
        "schema_version": "1.0",
        "prompt_version": "0.2.0",
        "source": "grafana-mcp",
        "description": functionality.description,
        "metadata": {
            "topic": app.title(),
            "tone": "technical and precise",
            "style": f"{app.title()} functionality",
        },
        "identity": {
            "role": f"{app.title()} {functionality.name.replace('_', ' ').title()} Specialist",
            "goal": (
                f"Complete the {functionality.name.replace('_', ' ')} use case "
                f"of {app} using only its snapshot tools."
            ),
            "personality": ["methodical", "provenance-aware"],
        },
        "instructions": {
            "core_directive": directive,
            "quality_checklist": [
                "the grafana namespace was available and handshake was ready before the first tool call",
                "every step's check passed before the next step ran",
                "every tool named in this prompt exists in the upstream snapshot",
                "every write-capable call carried confirm=true and was approved by the operator switch",
                "refusals are reported to the operator, never retried silently",
            ],
        },
        "agent": {
            "kind": "operator",
            "tools": namespaced,
            "skills": [app, skill_name(app, functionality.name)],
            "data": {
                "reads": list(functionality.reads),
                "writes": list(functionality.writes),
            },
            "guardrails": {
                "approval_required": [
                    f"{app}_{tool}"
                    for tool in functionality.tools
                    if tool in GATED_TOOLS
                ],
                "never": list(_FUNCTION_NEVER),
            },
            "outputs": [
                f"a summary of the {functionality.name.replace('_', ' ')} work "
                "and the names of the confirming calls"
            ],
        },
        "skills": [app, skill_name(app, functionality.name)],
        "tools": namespaced,
        "requires_namespace": app,
    }


def _role_prompt(
    source: GrafanaSource, role, snapshot: ToolSnapshot
) -> dict[str, object]:
    app = source.app
    by_name = {f.name: f for f in source.functionalities}
    tools: list[str] = []
    skills = [app]
    for name in role.functionalities:
        func = by_name[name]
        _check_tools(app, func.tools, snapshot)
        skills.append(skill_name(app, name))
        tools += [f"{app}_{t}" for t in func.tools if f"{app}_{t}" not in tools]
    directive = (
        f"You are the {role.title}. {role.goal} Work only through the "
        f"`{app}` namespace of the grafana-mcp connector; call `handshake` first. "
        "For each task load the matching skill, follow its numbered steps in "
        "order, pass each step's check before continuing, and use its "
        "error-recovery table on failure. Skills: "
        + ", ".join(f"`{s}`" for s in skills)
        + ". Require approval before any tool listed under approval_required, "
        "carry confirm=true on every write-capable call, and report every "
        "result. "
        + _approval_paragraph(app, tools, _READS)
    )
    return {
        "task": f"{app}-{role.name}",
        "type": "prompt",
        "schema_version": "1.0",
        "prompt_version": "0.2.0",
        "source": "grafana-mcp",
        "description": f"Agent definition for the {role.title}.",
        "title": role.title,
        "metadata": {
            "topic": app.title(),
            "tone": "technical and precise",
            "style": f"{app.title()} agent",
        },
        "identity": {"role": role.title, "goal": role.goal},
        "instructions": {
            "core_directive": directive,
            "quality_checklist": [
                "handshake was ready before the first tool call",
                "every step's check passed before the next step ran",
                "every write-capable call carried confirm=true",
                "approval was obtained for every approval_required tool",
            ],
        },
        "agent": {
            "kind": "operator" if role.name == "operator" else "business-role",
            **({} if role.name == "operator" else {"business_role": role.name}),
            "tools": tools,
            "skills": skills,
            "data": {
                "reads": list(role.reads),
                "writes": list(role.writes),
            },
            "guardrails": {
                "approval_required": [
                    *role.approval_required,
                    *(
                        t
                        for t in tools
                        if t.removeprefix(f"{app}_") in GATED_TOOLS
                        and t not in role.approval_required
                    ),
                ],
                "never": list(role.never),
            },
            "outputs": list(role.outputs),
        },
        "skills": skills,
        "tools": tools,
        "requires_namespace": app,
    }


def render_prompts(source: GrafanaSource, snapshot: ToolSnapshot) -> Mapping[str, str]:
    """``grafana-<name>.json`` file names to their JSON text."""
    rendered: dict[str, str] = {}
    for functionality in source.functionalities:
        _check_tools(source.app, functionality.tools, snapshot)
        name = f"{source.app}-{functionality.name}.json"
        rendered[name] = _dump(_prompt(source, functionality, snapshot))
    for role in source.roles:
        rendered[f"{source.app}-{role.name}.json"] = _dump(
            _role_prompt(source, role, snapshot)
        )
    return rendered


def _dump(document: dict[str, object]) -> str:
    return json.dumps(document, indent=2, ensure_ascii=True) + "\n"


def unassigned_tools(source: GrafanaSource, snapshot: ToolSnapshot) -> list[str]:
    """Snapshot tools no functionality names; a report line, not a failure."""
    named = {
        tool for functionality in source.functionalities for tool in functionality.tools
    }
    return sorted(tool_names(snapshot) - named)
