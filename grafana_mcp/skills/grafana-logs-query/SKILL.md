---
name: grafana-logs-query
skill_type: skill
description: >-
  Query log streams from Loki, CloudWatch Logs, Cloud Logging, Azure Log Analytics, Elasticsearch and Quickwit, and audit Loki label strategy. Use when the agent needs log lines, log volume or label structure from the instance's logging datasources. Do NOT use for metric values or trace spans; those live in the metrics and traces skills.
license: MIT
tags: [grafana, logs_query, mcp]
metadata:
  author: Knuckles-Team
  version: '0.2.0'
---

# Grafana: logs query

Query log streams from Loki, CloudWatch Logs, Cloud Logging, Azure Log Analytics, Elasticsearch and Quickwit, and audit Loki label strategy.

## When to use

the agent needs log lines, log volume or label structure from the instance's logging datasources.

## When NOT to use

metric values or trace spans; those live in the metrics and traces skills.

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
| `grafana_query_loki_logs` | Executes a log query against a Loki or VictoriaLogs datasource and returns matching log entries (or metric samples on Loki). |
| `grafana_query_loki_patterns` | Retrieves detected log patterns from a Loki datasource for a given stream selector and time range. |
| `grafana_query_loki_stats` | Retrieves index-level statistics about log streams matching a given selector within a Loki or VictoriaLogs datasource and time range. |
| `grafana_list_loki_label_names` | Lists all available label/field names (keys) found in logs within a specified Loki or VictoriaLogs datasource and time range. |
| `grafana_list_loki_label_values` | Retrieves all unique values associated with a specific `labelName` within a Loki or VictoriaLogs datasource and time range. |
| `grafana_analyze_loki_labels` | Audits a Loki label strategy and optionally diagnoses query performance. |
| `grafana_suggest_loki_alloy_label_config` | Generates an Alloy loki. |
| `grafana_query_cloudwatch_logs` | Run a CloudWatch Logs Insights query against one or more log groups via Grafana and return the result rows. |
| `grafana_list_cloudwatch_log_groups` | List CloudWatch log group names, optionally filtered by name prefix. |
| `grafana_list_cloudwatch_log_group_fields` | List the fields discovered in a CloudWatch log group, for use in Logs Insights queries. |
| `grafana_query_cloud_logging` | Query logs from a Google Cloud Logging datasource using the Cloud Logging query language. |
| `grafana_list_cloud_logging_buckets` | List the log buckets in a GCP project, as '<location>/buckets/<name>' (e. |
| `grafana_list_cloud_logging_projects` | List the GCP project IDs the Google Cloud Logging datasource's credentials can read logs from (at most 100; 'query' narrows the list). |
| `grafana_list_cloud_logging_views` | List the log views in a log bucket (e. |
| `grafana_query_azure_log_analytics` | Run a KQL query against Azure Log Analytics workspaces through an Azure Monitor datasource. |
| `grafana_query_elasticsearch` | Executes a search query against an Elasticsearch or OpenSearch datasource and retrieves matching documents. |
| `grafana_query_quickwit` | Executes a search query against a Quickwit datasource and retrieves matching documents. |

## Steps

1. **Discover the label structure before querying.**
   - Tool: `grafana_list_loki_label_names`
   - Arguments:

     ```json
     {}
     ```

   - Check: The result lists the stream labels that exist.
2. **Query the log lines with a selector and a bounded time range.**
   - Tool: `grafana_query_loki_logs`
   - Arguments:

     ```json
     {"query": "{job=\"loki\"} |~ \"error\"", "limit": 50, "start": "2026-12-07T00:00:00Z", "end": "2026-12-07T01:00:00Z"}
     ```

   - Check: The response carries log lines or an explicit empty result.
3. **Audit a suspect label strategy before trusting its queries.**
   - Tool: `grafana_analyze_loki_labels`
   - Check: The verdicts name the missing base labels.

## Error recovery

| Symptom | Likely cause | Fix |
|---|---|---|
| `handshake` returns `ready: false` | The binary is missing, the instance URL is unreachable, or the token is unset or rejected | Follow the payload hint: install the `mcp-grafana` binary, fix `GRAFANA_URL`, or rotate the service-account token in `GRAFANA_MCP_API_KEY`; then call `handshake` again. |
| `registry_status` shows the `grafana` upstream `unavailable` with `UPSTREAM_SPAWN_FAILED` | The `mcp-grafana` binary is not on the connector's PATH, or the token reference does not resolve | Install the release binary on the connector host and set `GRAFANA_MCP_API_KEY` on the connector process, then call `registry_status` again. |
| No `grafana_*` tools are listed | The `grafana` namespace was deactivated or lazy activation is on | Call `registry_activate` with the namespace `grafana`, then list tools again. |

## Related

- Router skill `grafana`; prompt `grafana-logs_query`.
- Refusals are reported to the operator and never retried past the recovery rows above.
