---
name: grafana-databases-query
skill_type: skill
description: >-
  Query SQL and InfluxDB datasources, inspect database schema, and review database-obey-yourself recommendations and top queries. Use when the agent needs rows, schema or database performance detail from the instance's SQL-style datasources. Do NOT use for time-series metric queries against Prometheus or Graphite; those live in the metrics skill.
license: MIT
tags: [grafana, databases_query, mcp]
metadata:
  author: Knuckles-Team
  version: '0.2.0'
---

# Grafana: databases query

Query SQL and InfluxDB datasources, inspect database schema, and review database-obey-yourself recommendations and top queries.

## When to use

the agent needs rows, schema or database performance detail from the instance's SQL-style datasources.

## When NOT to use

time-series metric queries against Prometheus or Graphite; those live in the metrics skill.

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
| `grafana_query_sql` | Query ClickHouse, Snowflake, Athena, MySQL, PostgreSQL, MSSQL, or BigQuery via Grafana. |
| `grafana_list_sql_databases` | List databases, schemas, or catalogs. |
| `grafana_list_sql_tables` | List SQL tables and available metadata. |
| `grafana_describe_sql_table` | Describe SQL columns: names, types, and available metadata. |
| `grafana_query_influxdb` | Query an InfluxDB datasource via Grafana. |
| `grafana_get_dbo11y_instance` | Get one database instance's current performance rollup from Grafana Database Observability: request rate, error ratio, and mean latency over the last 5 minutes, plus CPU utilization for AWS instances. |
| `grafana_get_dbo11y_instance_detail` | Get one of two kinds of detail for a database instance, from Grafana Database Observability. |
| `grafana_get_dbo11y_query_detail` | Get one of five kinds of detail for a single query, from Grafana Database Observability. |
| `grafana_list_dbo11y_instances` | List the database instances monitored by Grafana Database Observability — MySQL and PostgreSQL on AWS RDS, Aurora, Azure Database and Google Cloud SQL, or self-managed. |
| `grafana_list_dbo11y_recommendations` | List the recommendations Grafana Database Observability raises about monitored database instances: what fired, on which instance (and query), how severe it is, whether it is still firing, and when. |
| `grafana_list_dbo11y_top_queries` | List an instance's statements ranked by database load (db_load, the average number of sessions executing each statement), from Grafana Database Observability. |

## Steps

1. **Discover the databases and tables in scope.**
   - Tool: `grafana_list_sql_tables`
   - Check: The result lists the tables of the chosen database.
2. **Describe the table before writing any query against it.**
   - Tool: `grafana_describe_sql_table`
   - Check: The schema columns and types are visible.
3. **Run a read-only query; remember SQL queries are write-capable and gate.**
   - Tool: `grafana_query_sql`
   - Arguments:

     ```json
     {"query": "SELECT 1", "datasourceUid": "<uid>"}
     ```

   - Check: The response carries rows or an explicit error.

## Error recovery

| Symptom | Likely cause | Fix |
|---|---|---|
| `handshake` returns `ready: false` | The binary is missing, the instance URL is unreachable, or the token is unset or rejected | Follow the payload hint: install the `mcp-grafana` binary, fix `GRAFANA_URL`, or rotate the service-account token in `GRAFANA_MCP_API_KEY`; then call `handshake` again. |
| `registry_status` shows the `grafana` upstream `unavailable` with `UPSTREAM_SPAWN_FAILED` | The `mcp-grafana` binary is not on the connector's PATH, or the token reference does not resolve | Install the release binary on the connector host and set `GRAFANA_MCP_API_KEY` on the connector process, then call `registry_status` again. |
| No `grafana_*` tools are listed | The `grafana` namespace was deactivated or lazy activation is on | Call `registry_activate` with the namespace `grafana`, then list tools again. |

## Related

- Router skill `grafana`; prompt `grafana-databases_query`.
- Refusals are reported to the operator and never retried past the recovery rows above.
