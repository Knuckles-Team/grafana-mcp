"""Render the Grafana skills.

Pure functions from the source and its tool snapshot to Markdown. The
router skill ``grafana`` lists every snapshot tool exactly once as
``grafana_<tool>`` with its first description sentence, the shared
prerequisites, the functionality skills and a shared recovery table.
Each functionality renders one skill ``grafana-<functionality>`` with
when to use and when not to use, numbered steps (one objective and one
check each), concrete tool-call arguments and an error-recovery table.
"""

from __future__ import annotations

from collections.abc import Mapping

from grafana_mcp.content_gen.errors import (
    CONTENT_SKILL_TOOL_UNKNOWN,
    ContentError,
)
from grafana_mcp.content_gen.sources import (
    Functionality,
    GrafanaSource,
    Recovery,
    ToolSnapshot,
    first_sentence,
    skill_name,
    tool_names,
)


def _check_tools(app: str, tools, snapshot: ToolSnapshot) -> None:
    known = tool_names(snapshot)
    for tool in tools:
        if tool not in known:
            raise ContentError(
                CONTENT_SKILL_TOOL_UNKNOWN,
                f"{app}: tool {tool!r} is not in the snapshot",
            )


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def _recovery_table(rows: tuple[Recovery, ...]) -> list[str]:
    lines = ["| Symptom | Likely cause | Fix |", "|---|---|---|"]
    for row in rows:
        lines.append(
            f"| {_cell(row.symptom)} | {_cell(row.cause)} | {_cell(row.fix)} |"
        )
    return lines


def _frontmatter(name: str, description: str, tags: list[str]) -> list[str]:
    return [
        "---",
        f"name: {name}",
        "skill_type: skill",
        "description: >-",
        f"  {description}",
        "license: MIT",
        f"tags: [{', '.join(tags)}]",
        "metadata:",
        "  author: Knuckles-Team",
        "  version: '0.2.0'",
        "---",
    ]


def render_skill(source: GrafanaSource, snapshot: ToolSnapshot) -> str:
    """The Markdown text of the router skill ``skills/grafana/SKILL.md``."""
    app = source.app
    for func in source.functionalities:
        _check_tools(app, func.tools, snapshot)
    description = (
        f"{source.summary} Use when the agent must work with a live Grafana "
        "instance through the grafana_* tools and needs the right "
        "functionality skill. Do NOT use for Grafana Cloud account "
        "administration outside the configured instance, or for any other "
        "observability backend."
    )
    lines = _frontmatter(
        app, " ".join(description.split()), [app, "observability", "mcp"]
    )
    lines += [
        "",
        "# Grafana",
        "",
        "Router for the Grafana connector: one MCP server that proxies the "
        "first-party `mcp-grafana` upstream. Pick the functionality skill "
        "below, then follow its numbered steps.",
        "",
        "## When to use",
        "",
        source.summary,
        "",
        "## When NOT to use",
        "",
        "- Instance administration outside the configured URL: the connector "
        "only reaches the one instance `GRAFANA_URL` names.",
        "- Any other observability backend: use that backend's connector.",
        "",
        "## Prerequisites",
        "",
    ]
    lines += [f"- {item}" for item in source.prerequisites]
    lines += [
        "",
        "## Activation",
        "",
        f"The `{app}` namespace is active by default: the `{app}_*` tools are "
        "visible from the first tool list. If the operator set lazy "
        f"activation, call `registry_activate` with the namespace `{app}` "
        "before using any of them.",
        "",
        "## Write governance",
        "",
        "Tools the upstream does not annotate read-only are write-capable. "
        "With the operator switch closed they refuse with an actionable "
        "payload; with it open they need `confirm: true` on the call. "
        "Never retry past a refusal.",
        "",
        "## Tools",
        "",
        "| Tool | What it does |",
        "|---|---|",
    ]
    for tool in snapshot.tools:
        sentence = first_sentence(tool.description) or tool.name
        lines.append(f"| `{app}_{tool.name}` | {_cell(sentence)} |")
    lines += [
        "| `handshake` | Local readiness check: upstream binary, instance URL and token. |"
    ]
    if source.functionalities:
        lines += ["", "## Functionality skills", ""]
        lines += ["| Skill | Use it to |", "|---|---|"]
        for func in source.functionalities:
            lines.append(
                f"| `{skill_name(app, func.name)}` | {_cell(func.description)} |"
            )
    if source.data_locations:
        lines += ["", "## Where the data lives", ""]
        lines += [f"- **{loc.name}**: {loc.where}" for loc in source.data_locations]
    if source.recovery:
        lines += ["", "## Error recovery", ""]
        lines += _recovery_table(source.recovery)
    lines.append("")
    return "\n".join(lines)


def render_functionality_skill(
    source: GrafanaSource, func: Functionality, snapshot: ToolSnapshot
) -> str:
    """The Markdown text of one ``skills/grafana-<functionality>/SKILL.md``."""
    app = source.app
    _check_tools(app, func.tools, snapshot)
    name = skill_name(app, func.name)
    description = (
        f"{func.description} Use when {func.use_when[:1].lower()}"
        f"{func.use_when[1:]} Do NOT use for {func.not_for[:1].lower()}"
        f"{func.not_for[1:]}"
    )
    lines = _frontmatter(name, " ".join(description.split()), [app, func.name, "mcp"])
    lines += [
        "",
        f"# Grafana: {func.name.replace('_', ' ')}",
        "",
        func.description,
        "",
        "## When to use",
        "",
        func.use_when,
        "",
        "## When NOT to use",
        "",
        func.not_for,
        "",
        "## Before you start",
        "",
        f"- The `{app}` namespace is active (`registry_activate` otherwise).",
        "- Call `handshake` first; a `ready: false` report names the fix.",
        "- Write-capable tools gate: the operator switch plus `confirm: true`.",
    ]
    lines += [f"- {item}" for item in source.prerequisites]
    lines += ["", "## Tools", "", "| Tool | What it does |", "|---|---|"]
    by_name = {tool.name: tool for tool in snapshot.tools}
    for tool_name in func.tools:
        sentence = first_sentence(by_name[tool_name].description) or tool_name
        lines.append(f"| `{app}_{tool_name}` | {_cell(sentence)} |")
    lines += ["", "## Steps", ""]
    for index, step in enumerate(func.steps, 1):
        lines.append(f"{index}. **{step.do}**")
        if step.tool:
            lines.append(f"   - Tool: `{app}_{step.tool}`")
        if step.args:
            lines += [
                "   - Arguments:",
                "",
                "     ```json",
                f"     {step.args}",
                "     ```",
                "",
            ]
        if step.check:
            lines.append(f"   - Check: {step.check}")
    lines += ["", "## Error recovery", ""]
    lines += _recovery_table(func.recovery + source.recovery[:3])
    lines += [
        "",
        "## Related",
        "",
        f"- Router skill `{app}`; prompt `{app}-{func.name}`.",
        "- Refusals are reported to the operator and never retried past the "
        "recovery rows above.",
        "",
    ]
    return "\n".join(lines)


def render_skills(source: GrafanaSource, snapshot: ToolSnapshot) -> Mapping[str, str]:
    """Package-relative skill paths to their Markdown text."""
    files = {f"skills/{source.app}/SKILL.md": render_skill(source, snapshot)}
    for func in source.functionalities:
        files[f"skills/{skill_name(source.app, func.name)}/SKILL.md"] = (
            render_functionality_skill(source, func, snapshot)
        )
    return files
