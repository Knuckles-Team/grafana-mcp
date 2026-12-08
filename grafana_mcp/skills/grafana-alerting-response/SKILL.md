---
name: grafana-alerting-response
skill_type: skill
description: >-
  Read and change alert rules, routing, silences and alert groups. Use when the agent needs the alerting state of the instance or must change rules, routing or silences. Do NOT use for incident records and on-call rosters; those live in the incident skill.
license: MIT
tags: [grafana, alerting_response, mcp]
metadata:
  author: Knuckles-Team
  version: '0.2.0'
---

# Grafana: alerting response

Read and change alert rules, routing, silences and alert groups.

## When to use

the agent needs the alerting state of the instance or must change rules, routing or silences.

## When NOT to use

incident records and on-call rosters; those live in the incident skill.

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
| `grafana_alerting_rules_read` | List and inspect Grafana alert rules with filtering capabilities. |
| `grafana_alerting_rules_write` | Create, update, and delete Grafana alert rules. |
| `grafana_alerting_manage_routing` | Manage Grafana alerting routing configuration, including notification policies, contact points and time intervals. |
| `grafana_alerting_routing_write` | Create Grafana-managed contact points for alert notifications using operation 'create_contact_point'. |
| `grafana_alerting_silences_read` | List and inspect Grafana alerting silences. |
| `grafana_alerting_silences_write` | Create, update, and delete Grafana alerting silences. |
| `grafana_list_alert_groups` | List alert groups from Grafana OnCall with filtering options. |
| `grafana_get_alert_group` | Get a specific alert group from Grafana OnCall by its ID. |
| `grafana_update_alert_group` | Update the state of a Grafana OnCall alert group: acknowledge, unacknowledge, resolve, or unresolve it by ID. |

## Steps

1. **Read the current rules before touching them.**
   - Tool: `grafana_alerting_rules_read`
   - Check: The rule list shows the rules in scope.
2. **Check the alert groups when firing alerts drive the work.**
   - Tool: `grafana_list_alert_groups`
   - Check: The groups and their alert counts are visible.
3. **Apply the rule, routing or silence change with confirmation; alerting writes are write-capable.**
   - Tool: `grafana_alerting_rules_write`
   - Arguments:

     ```json
     {"confirm": true}
     ```

   - Check: The response confirms the change; read the rule back to verify.

## Error recovery

| Symptom | Likely cause | Fix |
|---|---|---|
| `handshake` returns `ready: false` | The binary is missing, the instance URL is unreachable, or the token is unset or rejected | Follow the payload hint: install the `mcp-grafana` binary, fix `GRAFANA_URL`, or rotate the service-account token in `GRAFANA_MCP_API_KEY`; then call `handshake` again. |
| `registry_status` shows the `grafana` upstream `unavailable` with `UPSTREAM_SPAWN_FAILED` | The `mcp-grafana` binary is not on the connector's PATH, or the token reference does not resolve | Install the release binary on the connector host and set `GRAFANA_MCP_API_KEY` on the connector process, then call `registry_status` again. |
| No `grafana_*` tools are listed | The `grafana` namespace was deactivated or lazy activation is on | Call `registry_activate` with the namespace `grafana`, then list tools again. |

## Related

- Router skill `grafana`; prompt `grafana-alerting_response`.
- Refusals are reported to the operator and never retried past the recovery rows above.
