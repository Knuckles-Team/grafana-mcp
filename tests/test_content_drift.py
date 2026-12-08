"""CONN-GRAFANA-MCP-R006: the committed content matches the snapshot.

The offline drift gate renders in memory and compares bytes with the
committed files. The functionality partition must name every snapshot
tool, and a render that names an unknown tool refuses.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent

pytestmark = pytest.mark.spec("CONN-GRAFANA-MCP-R006")


def test_committed_content_matches_snapshot() -> None:
    result = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "generate_grafana_content.py"),
            "--check",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"content drift: {result.stdout}\n{result.stderr}"


def test_functionality_partition_covers_the_snapshot() -> None:
    from grafana_mcp.content_gen.prompts import unassigned_tools
    from grafana_mcp.content_gen.sources import load_app_source, load_snapshot

    source = load_app_source(REPO_ROOT / "content" / "apps" / "grafana.yml")
    snapshot = load_snapshot(REPO_ROOT / "content" / "snapshots" / "grafana.tools.json")
    assert unassigned_tools(source, snapshot) == []


def test_render_refuses_an_unknown_tool() -> None:
    from grafana_mcp.content_gen.errors import (
        CONTENT_PROMPT_TOOL_UNKNOWN,
        CONTENT_SKILL_TOOL_UNKNOWN,
        ContentError,
    )
    from grafana_mcp.content_gen.prompts import render_prompts
    from grafana_mcp.content_gen.skill import render_skills
    from grafana_mcp.content_gen.sources import (
        Functionality,
        GrafanaSource,
        ToolInfo,
        ToolSnapshot,
    )

    snapshot = ToolSnapshot(
        app="grafana",
        version="0.0.0",
        tools=(ToolInfo(name="search_dashboards", description="Search."),),
    )
    source = GrafanaSource(
        app="grafana",
        summary="Fixture.",
        classes=(),
        functionalities=(
            Functionality(
                name="ghost",
                description="Names a tool the snapshot lacks.",
                tools=("missing_tool",),
            ),
        ),
    )
    with pytest.raises(ContentError) as excinfo:
        render_prompts(source, snapshot)
    assert excinfo.value.code == CONTENT_PROMPT_TOOL_UNKNOWN
    with pytest.raises(ContentError) as excinfo:
        render_skills(source, snapshot)
    assert excinfo.value.code == CONTENT_SKILL_TOOL_UNKNOWN
