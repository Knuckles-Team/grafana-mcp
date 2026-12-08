---
name: grafana-metrics-query
skill_type: skill
description: >-
  Query metrics from Prometheus, Graphite, CloudWatch and Azure Monitor, and run dashboard panel queries. Use when the agent needs metric values, series metadata or panel queries from the instance's datasources. Do NOT use for log lines, trace spans or profile samples; those live in the logs, traces and profiles skills.
license: MIT
tags: [grafana, metrics_query, mcp]
metadata:
  author: Knuckles-Team
  version: '0.2.0'
---

# Grafana: metrics query

Query metrics from Prometheus, Graphite, CloudWatch and Azure Monitor, and run dashboard panel queries.

## When to use

the agent needs metric values, series metadata or panel queries from the instance's datasources.

## When NOT to use

log lines, trace spans or profile samples; those live in the logs, traces and profiles skills.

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
| `grafana_query_prometheus` | Query a PromQL-compatible datasource (Prometheus, Thanos, Mimir, Cloud Monitoring, etc. |
| `grafana_query_prometheus_histogram` | Query Prometheus histogram percentiles from classic histogram '_bucket' series. |
| `grafana_list_prometheus_metric_names` | Lists metric names in a PromQL-compatible datasource (Prometheus, Thanos, Mimir, Cloud Monitoring, etc. |
| `grafana_list_prometheus_metric_metadata` | List Prometheus metric metadata. |
| `grafana_list_prometheus_label_names` | List label names in a PromQL-compatible datasource (Prometheus, Thanos, Mimir, Cloud Monitoring, etc. |
| `grafana_list_prometheus_label_values` | Gets the values for a specific label name in a PromQL-compatible datasource (Prometheus, Thanos, Mimir, Cloud Monitoring, etc. |
| `grafana_query_graphite` | Executes a Graphite render API query against a Graphite datasource and returns matching metric series with their datapoints. |
| `grafana_query_graphite_density` | Analyses metric data density for one or more Graphite series over a time window. |
| `grafana_list_graphite_metrics` | Discover available metric paths in a Graphite datasource by browsing the metric tree. |
| `grafana_list_graphite_tags` | List available tag names in a Graphite datasource that uses tag-based metrics. |
| `grafana_query_cloudwatch` | Query AWS CloudWatch metrics via Grafana. |
| `grafana_list_cloudwatch_metrics` | List metrics for a CloudWatch namespace. |
| `grafana_list_cloudwatch_namespaces` | List available CloudWatch namespaces (AWS/EC2, AWS/ECS, AWS/RDS, etc. |
| `grafana_list_cloudwatch_dimensions` | List dimension keys for a CloudWatch metric. |
| `grafana_list_cloudwatch_dimension_values` | List values for a CloudWatch dimension key (e. |
| `grafana_query_azure_monitor_metrics` | Query one metric for one Azure resource through a Grafana Azure Monitor datasource. |
| `grafana_query_azure_resource_graph` | Run an Azure Resource Graph KQL query through an Azure Monitor datasource to inventory Azure resources and their current state. |
| `grafana_run_panel_query` | Executes one or more dashboard panel queries with optional time range and variable overrides. |
| `grafana_get_panel_image` | Render a Grafana dashboard panel, full dashboard or Explore view as a PNG image. |

## Steps

1. **Find the metric names and labels that exist.**
   - Tool: `grafana_list_prometheus_metric_names`
   - Arguments:

     ```json
     {}
     ```

   - Check: The result lists candidate metric names.
2. **Run the query over the intended time range.**
   - Tool: `grafana_query_prometheus`
   - Arguments:

     ```json
     {"query": "rate(http_requests_total[5m])", "start": "2026-12-07T00:00:00Z", "end": "2026-12-07T01:00:00Z", "step": "60s"}
     ```

   - Check: The response carries series data or an explicit empty result.
3. **Reproduce a dashboard panel's exact queries when the dashboard is the source of truth.**
   - Tool: `grafana_run_panel_query`
   - Check: Each panel query ran with the overrides you passed.

## Error recovery

| Symptom | Likely cause | Fix |
|---|---|---|
| `handshake` returns `ready: false` | The binary is missing, the instance URL is unreachable, or the token is unset or rejected | Follow the payload hint: install the `mcp-grafana` binary, fix `GRAFANA_URL`, or rotate the service-account token in `GRAFANA_MCP_API_KEY`; then call `handshake` again. |
| `registry_status` shows the `grafana` upstream `unavailable` with `UPSTREAM_SPAWN_FAILED` | The `mcp-grafana` binary is not on the connector's PATH, or the token reference does not resolve | Install the release binary on the connector host and set `GRAFANA_MCP_API_KEY` on the connector process, then call `registry_status` again. |
| No `grafana_*` tools are listed | The `grafana` namespace was deactivated or lazy activation is on | Call `registry_activate` with the namespace `grafana`, then list tools again. |

## Related

- Router skill `grafana`; prompt `grafana-metrics_query`.
- Refusals are reported to the operator and never retried past the recovery rows above.
