# Grafana MCP
**Narrated overview:** [watch the video (about a minute)](https://github.com/Knuckles-Team/grafana-mcp/releases/download/video-0.1.0/final.mp4) ·
[poster frame](https://github.com/Knuckles-Team/grafana-mcp/releases/download/video-0.1.0/poster.png)

## CLI or API | MCP

![PyPI - Version](https://img.shields.io/pypi/v/grafana-mcp)
![MCP Server](https://badge.mcpx.dev?type=server 'MCP Server')
![PyPI - Downloads](https://img.shields.io/pypi/dd/grafana-mcp)
![GitHub Repo stars](https://img.shields.io/github/stars/Knuckles-Team/grafana-mcp)
![GitHub forks](https://img.shields.io/github/forks/Knuckles-Team/grafana-mcp)
![GitHub contributors](https://img.shields.io/github/contributors/Knuckles-Team/grafana-mcp)
![PyPI - License](https://img.shields.io/pypi/l/grafana-mcp)
![GitHub](https://img.shields.io/github/license/Knuckles-Team/grafana-mcp)
![GitHub last commit (by committer)](https://img.shields.io/github/last-commit/Knuckles-Team/grafana-mcp)
![GitHub pull requests](https://img.shields.io/github/issues-pr/Knuckles-Team/grafana-mcp)
![GitHub closed pull requests](https://img.shields.io/github/issues-pr-closed/Knuckles-Team/grafana-mcp)
![GitHub issues](https://img.shields.io/github/issues/Knuckles-Team/grafana-mcp)
![GitHub top language](https://img.shields.io/github/languages/top/Knuckles-Team/grafana-mcp)
![GitHub language count](https://img.shields.io/github/languages/count/Knuckles-Team/grafana-mcp)
![GitHub repo size](https://img.shields.io/github/repo-size/Knuckles-Team/grafana-mcp)
![GitHub repo file count (file type)](https://img.shields.io/github/directory-file-count/Knuckles-Team/grafana-mcp)
![PyPI - Wheel](https://img.shields.io/pypi/wheel/grafana-mcp)
![PyPI - Implementation](https://img.shields.io/pypi/implementation/grafana-mcp)

> **Documentation** — Installation, deployment, and usage are maintained in the
> [official documentation](https://knuckles-team.github.io/grafana-mcp/).

---

## Overview

**grafana-mcp** is a Model Context Protocol (MCP) server for Grafana
observability work. It **proxies the first-party `mcp-grafana` upstream**
instead of reimplementing it, and serves the packaged Grafana skills,
prompts and ontology alongside it. It is built on the shared connector SDK
(`scion-sdk`).

The upstream talks to a running Grafana instance (default
`localhost:3000`) with a service-account token. With the instance down, the
`grafana_*` calls return the upstream's actionable error text while the
server, the registry and the content keep serving.

---

## Key Features

- **Wraps, does not reimplement:** the upstream is a pooled stdio child
  namespaced `grafana`; every upstream tool is served as `grafana_<tool>`
  with the `scion/upstream` metadata, and upstream resources pass through
  unmodified.
- **Complete surface:** the declaration enables all 39 upstream tool
  categories — the full 142-tool catalog of the target release, not the
  flag-default subset — plus nine functionality skills and a router skill,
  one prompt per functionality plus operator and on-call role prompts, and
  an ontology of tool-use contracts and data locations.
- **Writes stay gated:** every tool the upstream does not annotate
  read-only is write-capable. With the operator switch closed they refuse
  with an actionable payload; with it open they need `confirm=true` on the
  very call. The child gets a clean environment, and the upstream's
  anonymous usage statistics are opted out on the command line.
- **Readiness without guessing:** the connector-native `handshake` tool
  checks the upstream binary, the instance URL and the token with bounded
  local probes; no protocol traffic is made while the instance is down.
- **Drift gates:** a committed tool snapshot, byte-checked generated
  content and a live drift check against the upstream binary.

---

## MCP

### Available MCP Tools

The served surface is the upstream's full catalog (142 tools at the target
release), namespaced `grafana_*`, plus the connector-native tools:

| MCP Tool | Description |
|----------|-------------|
| `handshake` | Local readiness check: upstream binary on PATH, instance URL reachable, token valid. |
| `grafana_query_prometheus`, `grafana_query_loki_logs`, `grafana_search_tempo_traces`, `grafana_query_sql`, … | The full upstream catalog: metrics, logs, traces, profiles, databases, dashboards, folders, snapshots, alerting, incidents, on-call, annotations, datasources, provisioning, plugins, RBAC, the assistant, notebooks and the agent-observability evaluation surfaces. |
| `registry_list_namespaces`, `registry_activate`, `registry_deactivate`, `registry_status` | SDK registry tools for the upstream namespace. |

Write-capable tools (31 at the target release) list a `confirm` parameter;
read tools run directly.

### Skills and prompts

| Skill | Use it to |
|-------|-----------|
| `grafana` | Router: pick the functionality skill. |
| `grafana-metrics-query` | Prometheus, Graphite, CloudWatch, Azure Monitor, panel queries. |
| `grafana-logs-query` | Loki, CloudWatch/Cloud Logging, Azure, Elasticsearch, Quickwit. |
| `grafana-traces-and-profiles` | Tempo, X-Ray, Pyroscope. |
| `grafana-databases-query` | SQL, InfluxDB, database-obey-yourself detail. |
| `grafana-dashboards-work` | Dashboards, folders, versions, snapshots, deep links. |
| `grafana-alerting-response` | Alert rules, routing, silences, alert groups. |
| `grafana-incident-response` | Incidents, activity, annotations, on-call rosters. |
| `grafana-datasource-provisioning` | Datasources, provisioning, plugins, RBAC, docs, raw API. |
| `grafana-assistant-and-notebooks` | Assistant, notebooks, agent-observability evaluations. |

Every skill has numbered steps (one objective and one check each), concrete
tool arguments, an error-recovery table, and when-to-use and
when-not-to-use guidance. Prompts are served as `grafana-<functionality>`,
`grafana-operator` and `grafana-sre_oncall`.

### MCP Configuration Examples

#### stdio Transport (local IDEs: Cursor, Claude Desktop, VS Code)

```json
{
  "mcpServers": {
    "grafana": {
      "command": "uvx",
      "args": ["--from", "grafana-mcp[mcp]", "grafana-mcp"],
      "env": {
        "SCION_UPSTREAMS_INHERIT_ENV": "PATH,HOME,LANG,GRAFANA_URL"
      }
    }
  }
}
```

Set `GRAFANA_MCP_API_KEY` (the service-account token) and `GRAFANA_URL` on
the connector process through your secret manager or launcher environment —
never as a tool argument and never committed.

#### Streamable-HTTP Transport (networked)

```sh
grafana-mcp --transport streamable-http --host 0.0.0.0 --port 8000
```

The instance token grants whatever RBAC role the service account holds:
keep the connector on a trusted network and open the write switch only when
you mean it.

---

## Environment Variables

| Setting | Meaning | Start value |
|---|---|---|
| `GRAFANA_MCP_API_KEY` | The Grafana service-account token (secret; crosses to the child only as the declared reference) | unset |
| `GRAFANA_URL` | The instance URL (non-secret; inherited by the upstream child) | `http://localhost:3000` |
| `GRAFANA_MCP_ALLOW_WRITES` | The operator write switch; only exactly `1` opens it | unset (closed) |
| `SCION_UPSTREAMS_INHERIT_ENV` | The child environment whitelist that carries the rows above | `PATH,HOME,LANG,GRAFANA_URL` |
| `SCION_UPSTREAMS_FILE` | An operator overlay TOML | unset |

---

## Installation

```sh
pip install "grafana-mcp[mcp]"
# the upstream binary must be on PATH: install mcp-grafana v2.5.0 from
# its release archive (tarball checksums and signature route published)
export GRAFANA_MCP_API_KEY=<service-account token>
export GRAFANA_URL=http://localhost:3000
grafana-mcp                       # serve the MCP server (stdio by default)
```

The upstream is a single release binary; it needs no runtime of its own.

---

## Documentation

See [docs/](docs/index.md): overview, architecture, installation, usage,
deployment, glossary. Specs live under `specs/`.

## Development

```sh
scripts/bootstrap.sh                    # pinned environment + hooks
uvx pre-commit run --all-files          # the gate
uv run pytest tests -q                  # the suite (hermetic: fixture upstream)
uv run python scripts/generate_grafana_content.py --check   # content drift gate
uv run python scripts/generate_grafana_content.py --live    # live drift gate (needs the binary)
```

## Repository Owners

Maintained by the Knuckles Team.

## Contribute

Open an issue or a pull request on [GitHub](https://github.com/Knuckles-Team/grafana-mcp). Every change carries a `Spec:` trailer; see `AGENTS.md`.
