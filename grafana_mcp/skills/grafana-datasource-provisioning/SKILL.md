---
name: grafana-datasource-provisioning
skill_type: skill
description: >-
  Inspect and change datasources, validate provisioning files, manage plugins, read RBAC and identity, and reach the documentation and raw API surfaces. Use when the agent needs datasource, plugin, RBAC, identity or documentation state, or must provision. Do NOT use for dashboard content or alert rules; those live in their own skills.
license: MIT
tags: [grafana, datasource_provisioning, mcp]
metadata:
  author: Knuckles-Team
  version: '0.2.0'
---

# Grafana: datasource provisioning

Inspect and change datasources, validate provisioning files, manage plugins, read RBAC and identity, and reach the documentation and raw API surfaces.

## When to use

the agent needs datasource, plugin, RBAC, identity or documentation state, or must provision.

## When NOT to use

dashboard content or alert rules; those live in their own skills.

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
| `grafana_list_datasources` | List all configured datasources in Grafana. |
| `grafana_get_datasource` | Retrieves detailed information about a specific datasource by UID or name. |
| `grafana_create_datasource` | Create a datasource in two steps. |
| `grafana_update_datasource` | Update non-secret datasource fields by UID in two steps. |
| `grafana_check_datasources_health` | Check datasource health. |
| `grafana_list_provisioning_repositories` | List provisioning repositories (e. |
| `grafana_validate_provisioning_file` | Validate a file in a provisioning repository at a given branch or commit by dry-run applying it. |
| `grafana_get_plugin` | Check whether a Grafana plugin is installed and retrieve its details (name, version, type, enabled status). |
| `grafana_install_plugin` | Install a Grafana plugin by its plugin ID. |
| `grafana_search_plugin_information` | Search the Grafana plugin catalog by keyword, purpose, or partial name (e. |
| `grafana_user_info` | Get information about the current Grafana identity: login, email, name, whether it is a Grafana (server) admin, the current organization, and the organizations it can access (with roles). |
| `grafana_list_users_by_org` | List users in the Grafana organization, optionally filtered by a search query. |
| `grafana_list_all_roles` | List all roles in Grafana. |
| `grafana_list_user_roles` | List all roles assigned to one or more users. |
| `grafana_list_team_roles` | List all roles assigned to one or more teams. |
| `grafana_list_teams` | Search for Grafana teams by a query string. |
| `grafana_get_role_assignments` | List all assignments for a specific role, showing which users, teams, and service accounts have been assigned this role. |
| `grafana_get_role_details` | Get detailed information about a specific Grafana role by its UID, including permissions, metadata, and configuration. |
| `grafana_get_resource_description` | List available permissions and assignment capabilities for a Grafana resource type. |
| `grafana_get_resource_permissions` | List all permissions set on a specific Grafana resource (e. |
| `grafana_grafana_api_request` | Make an authenticated HTTP request to the Grafana API. |
| `grafana_search_docs` | Search Grafana documentation. |
| `grafana_get_doc` | Fetch a Grafana documentation page. |

## Steps

1. **Read the datasources and their health before any change.**
   - Tool: `grafana_check_datasources_health`
   - Arguments:

     ```json
     {}
     ```

   - Check: Every datasource reports healthy or names its failure.
2. **Check the instance identity and the RBAC scope you act under.**
   - Tool: `grafana_user_info`
   - Check: The login, org and admin flags match the expectation.
3. **Apply datasource, plugin or raw-API changes with confirmation; provisioning and the raw API passthrough are write-capable.**
   - Tool: `grafana_create_datasource`
   - Arguments:

     ```json
     {"confirm": true}
     ```

   - Check: The new datasource lists and reports healthy.

## Error recovery

| Symptom | Likely cause | Fix |
|---|---|---|
| `handshake` returns `ready: false` | The binary is missing, the instance URL is unreachable, or the token is unset or rejected | Follow the payload hint: install the `mcp-grafana` binary, fix `GRAFANA_URL`, or rotate the service-account token in `GRAFANA_MCP_API_KEY`; then call `handshake` again. |
| `registry_status` shows the `grafana` upstream `unavailable` with `UPSTREAM_SPAWN_FAILED` | The `mcp-grafana` binary is not on the connector's PATH, or the token reference does not resolve | Install the release binary on the connector host and set `GRAFANA_MCP_API_KEY` on the connector process, then call `registry_status` again. |
| No `grafana_*` tools are listed | The `grafana` namespace was deactivated or lazy activation is on | Call `registry_activate` with the namespace `grafana`, then list tools again. |

## Related

- Router skill `grafana`; prompt `grafana-datasource_provisioning`.
- Refusals are reported to the operator and never retried past the recovery rows above.
