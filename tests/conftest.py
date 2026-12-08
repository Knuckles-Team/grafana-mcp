"""Fixtures: the fixture upstream on PATH and clean environments."""

from __future__ import annotations

import os
import stat
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def grafana_cli_factory(tmp_path, monkeypatch):
    """Place the fixture upstream on the PATH as ``mcp-grafana``.

    Returns ``make(**knobs) -> wrapper_path``. The factory prepends its
    bin directory to the PATH for the rest of the test.
    """
    fixture = Path(__file__).resolve().parent / "fixtures" / "fake_mcp_grafana.py"
    bin_dir = tmp_path / "grafana-bin"
    bin_dir.mkdir()
    monkeypatch.setenv("PATH", str(bin_dir) + os.pathsep + os.environ["PATH"])

    def make(*, die=False, drift=False, version="2.5.0-fixture"):
        # The declaration's secret reference must resolve for the child to
        # spawn; the fixture ignores the value, so a fixed fixture token
        # keeps every server test spawnable without a real credential.
        monkeypatch.setenv("GRAFANA_MCP_API_KEY", "fixture-token")
        wrapper = bin_dir / "mcp-grafana"
        env_lines = []
        if die:
            env_lines.append("GRAFANA_FIXTURE_DIE=1")
        if drift:
            env_lines.append("GRAFANA_FIXTURE_TOOL_DRIFT=1")
        body = "\n".join(f"export {line}\n" for line in env_lines)
        wrapper.write_text(
            "#!/bin/sh\n"
            + body
            + f'GRAFANA_FIXTURE_VERSION="{version}"\n'
            + "export GRAFANA_FIXTURE_VERSION\n"
            + f'exec "{sys.executable}" "{fixture}" "$@"\n',
            encoding="utf-8",
        )
        wrapper.chmod(wrapper.stat().st_mode | stat.S_IEXEC)
        return wrapper

    return make


@pytest.fixture
def clean_upstream_env(monkeypatch):
    """Remove the upstream knobs and connector env so a test sets them explicitly."""
    for var in (
        "SCION_UPSTREAMS_FILE",
        "SCION_UPSTREAMS_DISABLED",
        "SCION_UPSTREAMS_INHERIT_ENV",
        "SCION_UPSTREAM_ACTIVATION",
        "GRAFANA_MCP_API_KEY",
        "GRAFANA_URL",
        "GRAFANA_MCP_ALLOW_WRITES",
    ):
        monkeypatch.delenv(var, raising=False)


@pytest.fixture
def source_and_snapshot():
    """The authored source and the committed snapshot, for render tests."""
    from grafana_mcp.content_gen.sources import load_app_source, load_snapshot

    source = load_app_source(REPO_ROOT / "content" / "apps" / "grafana.yml")
    snapshot = load_snapshot(REPO_ROOT / "content" / "snapshots" / "grafana.tools.json")
    return source, snapshot
