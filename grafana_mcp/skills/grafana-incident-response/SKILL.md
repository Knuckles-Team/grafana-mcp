---
name: grafana-incident-response
skill_type: skill
description: >-
  List, read and update incidents; add activity; manage annotations and read the on-call roster. Use when the agent needs incident state, history or the on-call roster, or must act on an incident. Do NOT use for alert rule definitions; those live in the alerting skill.
license: MIT
tags: [grafana, incident_response, mcp]
metadata:
  author: Knuckles-Team
  version: '0.2.0'
---

# Grafana: incident response

List, read and update incidents; add activity; manage annotations and read the on-call roster.

## When to use

the agent needs incident state, history or the on-call roster, or must act on an incident.

## When NOT to use

alert rule definitions; those live in the alerting skill.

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
| `grafana_list_incidents` | List Grafana incidents. |
| `grafana_get_incident` | Get a single incident by ID. |
| `grafana_create_incident` | Create a new Grafana incident. |
| `grafana_update_incident` | Update an existing Grafana incident by ID. |
| `grafana_add_activity_to_incident` | Add a note (userNote activity) to an existing incident's timeline using its ID. |
| `grafana_list_incident_custom_fields` | List the custom fields configured for Grafana incidents, including their type and, for select fields, the options that may be chosen. |
| `grafana_get_current_oncall_users` | Get the list of users currently on-call for a specific Grafana OnCall schedule ID. |
| `grafana_list_oncall_schedules` | List Grafana OnCall schedules, optionally filtering by team ID. |
| `grafana_list_oncall_teams` | List teams configured in Grafana OnCall. |
| `grafana_list_oncall_users` | List users from Grafana OnCall. |
| `grafana_get_oncall_shift` | Get detailed information for a specific Grafana OnCall shift using its ID. |
| `grafana_get_annotation_tags` | Returns annotation tags with optional filtering by tag name. |
| `grafana_get_annotations` | Fetch Grafana annotations using filters such as dashboard UID, time range and tags. |
| `grafana_create_annotation` | Create a new annotation on a dashboard or panel. |
| `grafana_update_annotation` | Updates the provided properties of an annotation by ID. |
| `grafana_delete_annotation` | Permanently delete an annotation by ID. |

## Steps

1. **List the open incidents to find the one in scope.**
   - Tool: `grafana_list_incidents`
   - Check: The incident IDs and states are visible.
2. **Read the incident and its custom fields before acting.**
   - Tool: `grafana_get_incident`
   - Arguments:

     ```json
     {"incidentId": "<id>"}
     ```

   - Check: The incident detail and fields are visible.
3. **Record the action as activity with confirmation; incident updates are write-capable.**
   - Tool: `grafana_add_activity_to_incident`
   - Arguments:

     ```json
     {"incidentId": "<id>", "activity": "mitigation started", "confirm": true}
     ```

   - Check: The activity appears in the incident history.

## Error recovery

| Symptom | Likely cause | Fix |
|---|---|---|
| `handshake` returns `ready: false` | The binary is missing, the instance URL is unreachable, or the token is unset or rejected | Follow the payload hint: install the `mcp-grafana` binary, fix `GRAFANA_URL`, or rotate the service-account token in `GRAFANA_MCP_API_KEY`; then call `handshake` again. |
| `registry_status` shows the `grafana` upstream `unavailable` with `UPSTREAM_SPAWN_FAILED` | The `mcp-grafana` binary is not on the connector's PATH, or the token reference does not resolve | Install the release binary on the connector host and set `GRAFANA_MCP_API_KEY` on the connector process, then call `registry_status` again. |
| No `grafana_*` tools are listed | The `grafana` namespace was deactivated or lazy activation is on | Call `registry_activate` with the namespace `grafana`, then list tools again. |

## Related

- Router skill `grafana`; prompt `grafana-incident_response`.
- Refusals are reported to the operator and never retried past the recovery rows above.
