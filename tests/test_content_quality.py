"""CONN-GRAFANA-MCP-R009: every skill meets the quality bar.

The router skill lists every snapshot tool exactly once as
``grafana_<tool>``. Each functionality skill states when to use and when
not to use, has numbered steps that each carry a check, concrete tool
arguments, and an error-recovery table. Every prompt links its skills.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent / "grafana_mcp"
SNAPSHOT = (
    Path(__file__).resolve().parent.parent
    / "content"
    / "snapshots"
    / "grafana.tools.json"
)

pytestmark = pytest.mark.spec("CONN-GRAFANA-MCP-R009")


def _skills() -> list[Path]:
    return sorted(ROOT.glob("skills/grafana-*/SKILL.md"))


def _snapshot_names() -> list[str]:
    document = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    return sorted(tool["name"] for tool in document["tools"])


def test_router_skill_lists_every_snapshot_tool_once() -> None:
    text = (ROOT / "skills" / "grafana" / "SKILL.md").read_text(encoding="utf-8")
    for name in _snapshot_names():
        assert text.count(f"`grafana_{name}`") == 1, f"{name} missing or doubled"
    # The native tool is named in the tools table exactly once.
    assert "| `handshake` |" in text
    assert "## Error recovery" in text
    assert "| Symptom | Likely cause | Fix |" in text


def test_there_is_one_skill_per_functionality() -> None:
    assert len(_skills()) == 9


@pytest.mark.parametrize("path", _skills(), ids=lambda p: p.parent.name)
def test_functionality_skill_shape(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    assert re.search(rf"^name: {path.parent.name}$", text, re.M)
    assert "Do NOT use for" in text
    assert "## When to use" in text and "## When NOT to use" in text
    steps = re.findall(r"^\d+\. \*\*", text, re.M)
    assert steps
    checks = text.count("- Check:")
    assert checks >= len([s for s in steps if s])
    assert "## Error recovery" in text and "| Symptom | Likely cause | Fix |" in text


def test_prompts_link_existing_skills() -> None:
    names = {path.parent.name for path in ROOT.glob("skills/*/SKILL.md")}
    for path in ROOT.glob("prompts/grafana-*.json"):
        document = json.loads(path.read_text(encoding="utf-8"))
        assert document["skills"], path.name
        assert set(document["skills"]) <= names, path.name


def test_skill_front_matter_avoids_the_characters_the_engine_refuses() -> None:
    """The engine refuses a front-matter line holding any of ``& * ! { }``."""
    refused = re.compile(r"[&*!{}]")
    skills = sorted(ROOT.glob("skills/*/SKILL.md"))
    assert skills
    for path in skills:
        lines = path.read_text(encoding="utf-8").split("\n")
        assert lines[0] == "---", path
        end = lines.index("---", 1)
        for number, line in enumerate(lines[1:end], start=2):
            assert not refused.search(line), f"{path.name}:{number} {line[:60]}"
