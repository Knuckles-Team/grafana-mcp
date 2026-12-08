---
name: grafana-traces-and-profiles
skill_type: skill
description: >-
  Search, fetch, diff and aggregate traces from Tempo and X-Ray, and query CPU profiles from Pyroscope. Use when the agent needs trace spans, trace comparisons or profile samples from the instance's observability datasources. Do NOT use for metric values or log lines; those live in the metrics and logs skills.
license: MIT
tags: [grafana, traces_and_profiles, mcp]
metadata:
  author: Knuckles-Team
  version: '0.2.0'
---

# Grafana: traces and profiles

Search, fetch, diff and aggregate traces from Tempo and X-Ray, and query CPU profiles from Pyroscope.

## When to use

the agent needs trace spans, trace comparisons or profile samples from the instance's observability datasources.

## When NOT to use

metric values or log lines; those live in the metrics and logs skills.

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
| `grafana_get_tempo_trace` | Retrieve a specific trace by ID. |
| `grafana_search_tempo_traces` | Search for traces using TraceQL queries. |
| `grafana_diff_tempo_traces` | Compare two complete traces. |
| `grafana_query_tempo_exceptions` | Group exception messages on error spans by service, type and message, as the Traces Drilldown Exceptions tab does. |
| `grafana_query_tempo_metrics` | Compute trace-derived metrics using a TraceQL metrics query. |
| `grafana_list_tempo_attribute_names` | List available attribute names for TraceQL queries. |
| `grafana_list_tempo_attribute_values` | List values for a fully scoped attribute name (e. |
| `grafana_get_tempo_traceql_docs` | Retrieve TraceQL reference documentation with examples, covering attribute filters, aggregates, structural operators, and metrics queries. |
| `grafana_get_xray_trace` | Get one AWS X-Ray trace through an X-Ray datasource as a tree of segments and subsegments. |
| `grafana_search_xray_traces` | Search AWS X-Ray traces through an X-Ray datasource with an X-Ray filter expression. |
| `grafana_query_pyroscope` | Unified Pyroscope query tool for fetching profiles or metrics from Pyroscope. |
| `grafana_list_pyroscope_label_names` | Lists all available label names (keys) found in profiles within a specified Pyroscope datasource, time range, and optional label matchers. |
| `grafana_list_pyroscope_label_values` | Lists all available label values for a particular label name found in profiles within a specified Pyroscope datasource, time range, and optional label matchers. |
| `grafana_list_pyroscope_profile_types` | Lists all available profile types available in a specified Pyroscope datasource and time range. |

## Steps

1. **Search traces by service, duration and time range.**
   - Tool: `grafana_search_tempo_traces`
   - Check: The result lists candidate trace IDs.
2. **Fetch one trace and read its span tree.**
   - Tool: `grafana_get_tempo_trace`
   - Arguments:

     ```json
     {"traceId": "<trace-id>"}
     ```

   - Check: The response carries the spans with their timing.
3. **Compare a healthy and a slow trace when the difference is the question.**
   - Tool: `grafana_diff_tempo_traces`
   - Check: The summary names the differing spans.

## Error recovery

| Symptom | Likely cause | Fix |
|---|---|---|
| `handshake` returns `ready: false` | The binary is missing, the instance URL is unreachable, or the token is unset or rejected | Follow the payload hint: install the `mcp-grafana` binary, fix `GRAFANA_URL`, or rotate the service-account token in `GRAFANA_MCP_API_KEY`; then call `handshake` again. |
| `registry_status` shows the `grafana` upstream `unavailable` with `UPSTREAM_SPAWN_FAILED` | The `mcp-grafana` binary is not on the connector's PATH, or the token reference does not resolve | Install the release binary on the connector host and set `GRAFANA_MCP_API_KEY` on the connector process, then call `registry_status` again. |
| No `grafana_*` tools are listed | The `grafana` namespace was deactivated or lazy activation is on | Call `registry_activate` with the namespace `grafana`, then list tools again. |

## Related

- Router skill `grafana`; prompt `grafana-traces_and_profiles`.
- Refusals are reported to the operator and never retried past the recovery rows above.
