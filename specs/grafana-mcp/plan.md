# CONN-GRAFANA-MCP — Design and implementation plan

Governing specification: [spec.md](spec.md).

## Summary

The connector declares one stdio upstream, the first-party Grafana MCP server `mcp-grafana`, and lets the shared SDK own the registry, the pool, the namespacing and the drift state. The package adds four things: the declaration module, the native `handshake` tool, the write-governance middleware, and the content tier with its drift gates.

Component: Connector integration
References: [Connector SDK](https://github.com/Knuckles-Team/scion-sdk)
Code: ../../grafana_mcp/upstreams.py ../../grafana_mcp/__init__.py ../../grafana_mcp/mcp_server.py ../../grafana_mcp/mcp/__init__.py ../../grafana_mcp/governance.py ../../scripts/generate_grafana_content.py

## Technical Context

**Language/Version** Python >=3.12, <3.15.

**Primary Dependencies** `scion-sdk[mcp] >=0.7.1,<0.8` (registry, pool, content, confirmation helpers), `pyyaml` (authored content source), `fastmcp` and `mcp` through the SDK. Test: `pytest`, `pytest-asyncio`, `pytest-timeout`, `rdflib`.

**Storage** None at runtime. Two committed artifacts: `content/snapshots/grafana.tools.json` (generated) and the rendered content under the package.

**Testing** `pytest tests -q` against a fixture stdio child on PATH; offline content gate `--check`; live drift gate `--live` against the release binary.

**Target Platform** Linux console script over stdio; the Docker runtime image serves the same package.

**Project Type** Connector library plus console application.

**Performance Goals** `handshake` bounded: 2 s TCP, 5 s HTTP. Suite test timeout 60 s per test.

**Constraints** No native toolchain installs. No TLS verification bypass. No committed credential values. No second Grafana client.

**Scale/Scope** One upstream, 142 tools at the target release, one native tool, four registry tools.

## Constitution Check

The repository inherits the organization constitution; it holds no local copy. No principle is violated: the design adds no policy authority, no secret handling outside the SDK reference grammar, and no gate bypass. Pass.

## Project Structure

```text
grafana_mcp/
  __init__.py            the declared Connector value and readiness
  upstreams.py           the one UpstreamDecl and the env whitelist
  mcp_server.py           build_server / run console path
  governance.py            policy classes, Gate, GrafanaGovernance middleware
  mcp/__init__.py          the native handshake tool
  content_gen/             pure renderers and the source parser
  prompts/__init__.py      the prompt provider module
  skills/ prompts/ ontology/   generated content, served by the SDK
content/
  apps/grafana.yml          the authored half
  snapshots/grafana.tools.json  the generated half
scripts/
  generate_grafana_content.py    refresh / write / check / live
tests/
  conftest.py  fixtures/fake_mcp_grafana.py  test_*.py
```

## Phase 0: Research

Unknowns existed and are resolved in [research.md](research.md): the target release evidence, the catalog shape, the write classification and the credential grammar.

## Phase 1: Design

Written to [data-model.md](data-model.md) (entities and the snapshot shape) and [quickstart.md](quickstart.md) (the served proof path). No cross-repository contract is required: no row cites another repository's row.

**Owner.** This repository owns every row. The SDK owns the registry mechanism the rows depend on; no row is split across owners.

**Cohesion.** The declaration module owns child configuration alone; governance owns the write decision alone; content rendering owns bytes alone. The handshake owns readiness alone. Each lives beside what changes with it.

**Dependency direction.** Package code imports the SDK and the standard library only. The governance middleware imports the SDK confirmation helpers. Renderers import the parser, never the reverse. No upward dependency exists.

**Interface depth.** Two public surfaces hide the work: `build_server` (console and tests) and `handshake` (agents). `GrafanaGovernance` has one registration call site (`grafana_mcp/__init__.py::connector` via `extra_registrations`); the renderers have one call site each (`scripts/generate_grafana_content.py`).

**Special cases.** The `confirm` parameter is treated uniformly: injected at list time for gated tools, stripped for every proxied call, read-only tools ignore it. No branch patches one symptom.

**State.** The registry namespace lifecycle (inactive, starting, ready, degraded, unavailable, drifted, circuit_open) is the SDK's state machine; this connector adds no state of its own. The write gate is a per-call decision over two inputs (switch, confirmation), not a lifecycle.

**Environment.** The deployment varies four names, all configuration: `GRAFANA_MCP_API_KEY` (secret, connector process), `GRAFANA_URL` (non-secret, whitelisted to the child), `GRAFANA_MCP_ALLOW_WRITES` (connector-side switch), `SCION_UPSTREAMS_INHERIT_ENV` (whitelist override). The declaration module is the package's one configuration reader.

## Phase 2: Task approach

Producer first: the declaration (T001), then the surface (T002), then the three behaviours that ride on it (T003, T004, T005), then the gates (T006), the degradation (T007), the acceptance (T008) and the content tier (T009). Each task lands with its bound test in the same commit.

## Complexity Tracking

No violation. The middleware is the package's only dynamic behaviour; the rest is data and pure functions.

## Build contract

Gates: `ruff` (line length 88, rules E/F/I/UP/B), `pytest -q` (60 s per-test timeout), pre-commit wave per `.pre-commit-config.yaml`, offline content gate `python scripts/generate_grafana_content.py --check`, live gate `--live` as the operator step. Code shapes: declaration data only; renderers pure; one configuration reader module.

## Production caller chain

Console script `grafana-mcp` → `grafana_mcp/mcp_server.py::mcp_server` → SDK `run` → `build_server` → `_serve_hooks` (`grafana_mcp/__init__.py::connector` fields) → registry attach and governance registration. Agent path: client `tools/call` → `grafana_mcp/governance.py::GrafanaGovernance.on_call_tool` → SDK registry proxy → fixture or real child. Readiness path: SDK `Connector(readiness=...)` hook (`grafana_mcp/__init__.py::_upstream_readiness`) feeding the SDK health surface, plus the connector-native `handshake` tool (`grafana_mcp/mcp/__init__.py`) with its own bounded probe. Line numbers verify at landing; the chain names functions, which the gates resolve.

## Cross-repo seams

None. No row in this specification cites a row of another repository. The SDK is a pinned dependency, and its registry behaviour is proven here through the fixture boundary, not co-owned.
