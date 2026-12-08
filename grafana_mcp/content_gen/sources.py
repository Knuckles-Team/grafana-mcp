"""The authored Grafana source and the tool snapshot the renders read.

``content/apps/grafana.yml`` is the authored half (summary, domain
classes, functionalities); ``content/snapshots/grafana.tools.json`` is
the generated half (the upstream's ``tools/list`` at refresh time).
The record shapes and their row parsers live in ``records``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

from grafana_mcp.content_gen.records import (
    ALLOWED_PARENTS,
    AppClass,
    DataLocation,
    Functionality,
    GrafanaSource,
    Recovery,
    Role,
    Step,
    ToolInfo,
    ToolSnapshot,
    source_sections,
)

__all__ = [
    "ALLOWED_PARENTS",
    "AppClass",
    "DataLocation",
    "Functionality",
    "GrafanaSource",
    "Recovery",
    "Role",
    "Step",
    "ToolInfo",
    "ToolSnapshot",
    "first_sentence",
    "load_app_source",
    "load_snapshot",
    "skill_name",
    "tool_names",
]


def load_app_source(path: Path) -> GrafanaSource:
    """Parse the authored source; the app name must match the file."""
    document = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    app = document.get("app")
    if not isinstance(app, str) or app != path.stem:
        raise ValueError(f"{path.name}: the app name must match the file name")
    sections = source_sections(document)
    functionalities = sections["functionalities"]
    roles = sections["roles"]
    known = {func.name for func in functionalities}
    for role in roles:
        for name in role.functionalities:
            if name not in known:
                raise ValueError(f"role {role.name}: unknown functionality {name!r}")
    return GrafanaSource(
        app=app,
        summary=sections["summary"],
        classes=sections["classes"],
        functionalities=functionalities,
        prerequisites=sections["prerequisites"],
        data_locations=sections["data_locations"],
        recovery=sections["recovery"],
        roles=roles,
    )


def load_snapshot(path: Path) -> ToolSnapshot:
    """Parse one committed tool snapshot, sorted by tool name."""
    document = json.loads(path.read_text(encoding="utf-8"))
    tools = tuple(
        ToolInfo(
            name=str(item["name"]),
            description=str(item.get("description", "")),
            input_schema=dict(item.get("input_schema", {}) or {}),
        )
        for item in document.get("tools", [])
        if isinstance(item, dict) and item.get("name")
    )
    tools = tuple(sorted(tools, key=lambda tool: tool.name))
    return ToolSnapshot(
        app=str(document.get("app", path.stem.split(".")[0])),
        version=str(document.get("version", "")),
        tools=tools,
    )


def tool_names(snapshot: ToolSnapshot) -> frozenset[str]:
    """The snapshot's tool names, for catalog partition checks."""
    return frozenset(tool.name for tool in snapshot.tools)


def first_sentence(text: str) -> str:
    """The first sentence of a tool description, for tables and prompts."""
    text = text.strip()
    match = re.search(r"[^.!\?]+[.!\?]", text)
    if match is None:
        return text
    return match.group(0).strip()


def skill_name(app: str, functionality: str) -> str:
    """The Agent Skill name: lowercase with hyphens, matching its folder."""
    return f"{app}-{functionality.replace('_', '-')}"
