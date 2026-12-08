# Connector specifications

Follow the [shared spec standard](https://github.com/Knuckles-Team/pipelines/blob/main/reference/spec-standard.md).

## Owner map

| Prefix | Owner |
|---|---|
| `CONN` | This connector's external-system behavior |
| `GRAFANA` | This repository's concept registry |

- [`CONN-GRAFANA-MCP`](grafana-mcp/spec.md) — Integrate the Grafana upstream server `mcp-grafana` through the shared connector contracts, with gated write-capable tools and drift-held content.

The lifecycle generator owns delivery receipts. `status.json` is computed, never committed.
Run `pipelines-hook spec-status --write` after reviewed source changes enter Git history.
Run `pipelines-hook spec-standard` and `pipelines-hook spec-decomposition` before publishing source changes.
See the [delivery dashboard](https://knuckles-team.github.io/grafana-mcp/spec-delivery/).
