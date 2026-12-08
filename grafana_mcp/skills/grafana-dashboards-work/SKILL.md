---
name: grafana-dashboards-work
skill_type: skill
description: >-
  Search, read, update and version dashboards; manage folders, snapshots, deep links and panel images. Use when the agent needs to find, read or change dashboards, folders or snapshots in the instance. Do NOT use for alert rules or incident records; those live in the alerting and incident skills.
license: MIT
tags: [grafana, dashboards_work, mcp]
metadata:
  author: Knuckles-Team
  version: '0.2.0'
---

# Grafana: dashboards work

Search, read, update and version dashboards; manage folders, snapshots, deep links and panel images.

## When to use

the agent needs to find, read or change dashboards, folders or snapshots in the instance.

## When NOT to use

alert rules or incident records; those live in the alerting and incident skills.

## Before you start

- The `grafana` namespace is active (`registry_activate` otherwise).
- Call `handshake` first; a `ready: false` report names the fix.
- Write-capable tools gate: the operator switch plus `confirm: true`.
- A reachable Grafana instance named by `GRAFANA_URL` (default `localhost:3000`) and the `mcp-grafana` release binary on the connector host's PATH.
- A Grafana service-account token in `GRAFANA_MCP_API_KEY` on the connector process; the token never travels as a tool argument.
- Call the connector's `handshake` tool first: `ready: true` means the binary, the instance and the token all check out. `ready: false` names the fix.
- Write-capable tools (dashboard, alert, incident, annotation, datasource, notebook, plugin and evaluation management, the raw API passthrough) are gated: the operator switch `GRAFANA_MCP_ALLOW_WRITES` plus `confirm: true` on the call.
- The connector never opens its own client to Grafana; every instance action goes through a `grafana_*` tool.

## Tools

| Tool | What it does |
|---|---|
| `grafana_search_dashboards` | Search Grafana dashboards by query and/or folderUid, folderPath, tag, and starred. |
| `grafana_get_dashboard_by_uid` | Retrieves the complete dashboard, including panels, variables, and settings, for a specific dashboard identified by its UID. |
| `grafana_get_dashboard_property` | Get specific parts of a dashboard using JSONPath expressions to minimize context window usage. |
| `grafana_get_dashboard_summary` | Get a compact summary of a dashboard including title, panel count, panel types, variables, and other metadata without the full JSON. |
| `grafana_get_dashboard_panel_queries` | Retrieve panel queries from a Grafana dashboard. |
| `grafana_list_dashboard_versions` | List saved versions of a Grafana dashboard. |
| `grafana_update_dashboard` | Create or update a dashboard. |
| `grafana_search_folders` | Search for Grafana folders by a query string. |
| `grafana_create_folder` | Create a Grafana folder. |
| `grafana_generate_deeplink` | Generate deeplink URLs for Grafana resources. |
| `grafana_render_grafana_app` | Run a query tool and display its result in the interactive Grafana App. |
| `grafana_create_snapshot` | Create a Grafana snapshot from a full dashboard payload. |
| `grafana_get_snapshot` | Get a Grafana snapshot by key, including snapshot metadata and dashboard payload. |
| `grafana_list_snapshots` | List Grafana dashboard snapshots with optional query and result limit filters. |
| `grafana_delete_snapshot` | Delete a Grafana snapshot by snapshot key. |

## Steps

1. **Find the dashboard by title or tag.**
   - Tool: `grafana_search_dashboards`
   - Arguments:

     ```json
     {"query": "error rate"}
     ```

   - Check: The result lists the dashboard UID.
2. **Read the dashboard and its panel queries before any change.**
   - Tool: `grafana_get_dashboard_panel_queries`
   - Arguments:

     ```json
     {"uid": "<uid>"}
     ```

   - Check: Every panel query is visible with its datasource.
3. **Apply the change with confirmation; dashboard updates are write-capable.**
   - Tool: `grafana_update_dashboard`
   - Arguments:

     ```json
     {"uid": "<uid>", "dashboard": "<json>", "confirm": true}
     ```

   - Check: The response confirms the saved version; list_dashboard_versions shows it.

## Error recovery

| Symptom | Likely cause | Fix |
|---|---|---|
| `handshake` returns `ready: false` | The binary is missing, the instance URL is unreachable, or the token is unset or rejected | Follow the payload hint: install the `mcp-grafana` binary, fix `GRAFANA_URL`, or rotate the service-account token in `GRAFANA_MCP_API_KEY`; then call `handshake` again. |
| `registry_status` shows the `grafana` upstream `unavailable` with `UPSTREAM_SPAWN_FAILED` | The `mcp-grafana` binary is not on the connector's PATH, or the token reference does not resolve | Install the release binary on the connector host and set `GRAFANA_MCP_API_KEY` on the connector process, then call `registry_status` again. |
| No `grafana_*` tools are listed | The `grafana` namespace was deactivated or lazy activation is on | Call `registry_activate` with the namespace `grafana`, then list tools again. |

## Related

- Router skill `grafana`; prompt `grafana-dashboards_work`.
- Refusals are reported to the operator and never retried past the recovery rows above.
