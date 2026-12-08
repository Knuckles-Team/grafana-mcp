---
name: grafana
skill_type: skill
description: >-
  Grafana instance work through the first-party mcp-grafana upstream - query metrics, logs, traces, profiles and databases, work dashboards and folders, respond to alerts and incidents, provision datasources and plugins, and drive the assistant and notebook surfaces. Use when the agent must work with a live Grafana instance through the grafana_* tools and needs the right functionality skill. Do NOT use for Grafana Cloud account administration outside the configured instance, or for any other observability backend.
license: MIT
tags: [grafana, observability, mcp]
metadata:
  author: Knuckles-Team
  version: '0.2.0'
---

# Grafana

Router for the Grafana connector: one MCP server that proxies the first-party `mcp-grafana` upstream. Pick the functionality skill below, then follow its numbered steps.

## When to use

Grafana instance work through the first-party mcp-grafana upstream - query metrics, logs, traces, profiles and databases, work dashboards and folders, respond to alerts and incidents, provision datasources and plugins, and drive the assistant and notebook surfaces.

## When NOT to use

- Instance administration outside the configured URL: the connector only reaches the one instance `GRAFANA_URL` names.
- Any other observability backend: use that backend's connector.

## Prerequisites

- A reachable Grafana instance named by `GRAFANA_URL` (default `localhost:3000`) and the `mcp-grafana` release binary on the connector host's PATH.
- A Grafana service-account token in `GRAFANA_MCP_API_KEY` on the connector process; the token never travels as a tool argument.
- Call the connector's `handshake` tool first: `ready: true` means the binary, the instance and the token all check out. `ready: false` names the fix.
- Write-capable tools (dashboard, alert, incident, annotation, datasource, notebook, plugin and evaluation management, the raw API passthrough) are gated: the operator switch `GRAFANA_MCP_ALLOW_WRITES` plus `confirm: true` on the call.
- The connector never opens its own client to Grafana; every instance action goes through a `grafana_*` tool.

## Activation

The `grafana` namespace is active by default: the `grafana_*` tools are visible from the first tool list. If the operator set lazy activation, call `registry_activate` with the namespace `grafana` before using any of them.

## Write governance

Tools the upstream does not annotate read-only are write-capable. With the operator switch closed they refuse with an actionable payload; with it open they need `confirm: true` on the call. Never retry past a refusal.

## Tools

| Tool | What it does |
|---|---|
| `grafana_add_activity_to_incident` | Add a note (userNote activity) to an existing incident's timeline using its ID. |
| `grafana_agento11y_manage_agents` | Read the agent catalog of Grafana Agent Observability (the grafana-agento11y-app plugin): which agents send telemetry, what their system prompts and tools are, how their prompt versions evolved, and how each version scored. |
| `grafana_agento11y_manage_conversations` | List, search, and fetch LLM conversations from Grafana Agent Observability (the grafana-agento11y-app plugin). |
| `grafana_agento11y_manage_eval_collections` | Manage the curated conversations of Grafana Agent Observability (the grafana-agento11y-app plugin): bookmark conversations as saved conversations and group them into collections. |
| `grafana_agento11y_manage_eval_rules` | Manage the evaluation rules and guards of Grafana Agent Observability (the grafana-agento11y-app plugin): the configuration that decides when evaluators run. |
| `grafana_agento11y_manage_evaluators` | Manage the evaluator catalog of Grafana Agent Observability (the grafana-agento11y-app plugin): read evaluators, evaluator templates, and the judge model catalog, and create, test, or delete evaluators. |
| `grafana_agento11y_manage_experiments` | Manage the offline experiments of Grafana Agent Observability (the grafana-agento11y-app plugin), their trials, and their scores. |
| `grafana_agento11y_manage_generations` | Fetch a single LLM generation and its evaluation scores from Grafana Agent Observability (the grafana-agento11y-app plugin). |
| `grafana_agento11y_manage_test_suites` | Manage the test suites of Grafana Agent Observability (the grafana-agento11y-app plugin), their versions, and their test cases. |
| `grafana_alerting_manage_routing` | Manage Grafana alerting routing configuration, including notification policies, contact points and time intervals. |
| `grafana_alerting_routing_write` | Create Grafana-managed contact points for alert notifications using operation 'create_contact_point'. |
| `grafana_alerting_rules_read` | List and inspect Grafana alert rules with filtering capabilities. |
| `grafana_alerting_rules_write` | Create, update, and delete Grafana alert rules. |
| `grafana_alerting_silences_read` | List and inspect Grafana alerting silences. |
| `grafana_alerting_silences_write` | Create, update, and delete Grafana alerting silences. |
| `grafana_analyze_loki_labels` | Audits a Loki label strategy and optionally diagnoses query performance. |
| `grafana_ask_assistant` | Send a message to Grafana Assistant and wait for the full text reply. |
| `grafana_check_datasources_health` | Check datasource health. |
| `grafana_create_annotation` | Create a new annotation on a dashboard or panel. |
| `grafana_create_datasource` | Create a datasource in two steps. |
| `grafana_create_folder` | Create a Grafana folder. |
| `grafana_create_incident` | Create a new Grafana incident. |
| `grafana_create_notebook` | Create a Grafana notebook with a title and optional tags. |
| `grafana_create_snapshot` | Create a Grafana snapshot from a full dashboard payload. |
| `grafana_delete_annotation` | Permanently delete an annotation by ID. |
| `grafana_delete_notebook` | Delete a Grafana notebook by its UID. |
| `grafana_delete_snapshot` | Delete a Grafana snapshot by snapshot key. |
| `grafana_describe_sql_table` | Describe SQL columns: names, types, and available metadata. |
| `grafana_diff_tempo_traces` | Compare two complete traces. |
| `grafana_generate_deeplink` | Generate deeplink URLs for Grafana resources. |
| `grafana_get_alert_group` | Get a specific alert group from Grafana OnCall by its ID. |
| `grafana_get_annotation_tags` | Returns annotation tags with optional filtering by tag name. |
| `grafana_get_annotations` | Fetch Grafana annotations using filters such as dashboard UID, time range and tags. |
| `grafana_get_assertions` | Get assertion summary for a given entity with its type, name, env, site, namespace, and a time range |
| `grafana_get_current_oncall_users` | Get the list of users currently on-call for a specific Grafana OnCall schedule ID. |
| `grafana_get_dashboard_by_uid` | Retrieves the complete dashboard, including panels, variables, and settings, for a specific dashboard identified by its UID. |
| `grafana_get_dashboard_panel_queries` | Retrieve panel queries from a Grafana dashboard. |
| `grafana_get_dashboard_property` | Get specific parts of a dashboard using JSONPath expressions to minimize context window usage. |
| `grafana_get_dashboard_summary` | Get a compact summary of a dashboard including title, panel count, panel types, variables, and other metadata without the full JSON. |
| `grafana_get_datasource` | Retrieves detailed information about a specific datasource by UID or name. |
| `grafana_get_dbo11y_instance` | Get one database instance's current performance rollup from Grafana Database Observability: request rate, error ratio, and mean latency over the last 5 minutes, plus CPU utilization for AWS instances. |
| `grafana_get_dbo11y_instance_detail` | Get one of two kinds of detail for a database instance, from Grafana Database Observability. |
| `grafana_get_dbo11y_query_detail` | Get one of five kinds of detail for a single query, from Grafana Database Observability. |
| `grafana_get_doc` | Fetch a Grafana documentation page. |
| `grafana_get_incident` | Get a single incident by ID. |
| `grafana_get_notebook_by_uid` | Get a Grafana notebook by its UID. |
| `grafana_get_oncall_shift` | Get detailed information for a specific Grafana OnCall shift using its ID. |
| `grafana_get_panel_image` | Render a Grafana dashboard panel, full dashboard or Explore view as a PNG image. |
| `grafana_get_plugin` | Check whether a Grafana plugin is installed and retrieve its details (name, version, type, enabled status). |
| `grafana_get_query_examples` | Get example queries for a specific datasource type. |
| `grafana_get_resource_description` | List available permissions and assignment capabilities for a Grafana resource type. |
| `grafana_get_resource_permissions` | List all permissions set on a specific Grafana resource (e. |
| `grafana_get_role_assignments` | List all assignments for a specific role, showing which users, teams, and service accounts have been assigned this role. |
| `grafana_get_role_details` | Get detailed information about a specific Grafana role by its UID, including permissions, metadata, and configuration. |
| `grafana_get_snapshot` | Get a Grafana snapshot by key, including snapshot metadata and dashboard payload. |
| `grafana_get_tempo_trace` | Retrieve a specific trace by ID. |
| `grafana_get_tempo_traceql_docs` | Retrieve TraceQL reference documentation with examples, covering attribute filters, aggregates, structural operators, and metrics queries. |
| `grafana_get_xray_trace` | Get one AWS X-Ray trace through an X-Ray datasource as a tree of segments and subsegments. |
| `grafana_grafana_api_request` | Make an authenticated HTTP request to the Grafana API. |
| `grafana_install_plugin` | Install a Grafana plugin by its plugin ID. |
| `grafana_list_alert_groups` | List alert groups from Grafana OnCall with filtering options. |
| `grafana_list_all_roles` | List all roles in Grafana. |
| `grafana_list_cloud_logging_buckets` | List the log buckets in a GCP project, as '<location>/buckets/<name>' (e. |
| `grafana_list_cloud_logging_projects` | List the GCP project IDs the Google Cloud Logging datasource's credentials can read logs from (at most 100; 'query' narrows the list). |
| `grafana_list_cloud_logging_views` | List the log views in a log bucket (e. |
| `grafana_list_cloudwatch_dimension_values` | List values for a CloudWatch dimension key (e. |
| `grafana_list_cloudwatch_dimensions` | List dimension keys for a CloudWatch metric. |
| `grafana_list_cloudwatch_log_group_fields` | List the fields discovered in a CloudWatch log group, for use in Logs Insights queries. |
| `grafana_list_cloudwatch_log_groups` | List CloudWatch log group names, optionally filtered by name prefix. |
| `grafana_list_cloudwatch_metrics` | List metrics for a CloudWatch namespace. |
| `grafana_list_cloudwatch_namespaces` | List available CloudWatch namespaces (AWS/EC2, AWS/ECS, AWS/RDS, etc. |
| `grafana_list_dashboard_versions` | List saved versions of a Grafana dashboard. |
| `grafana_list_datasources` | List all configured datasources in Grafana. |
| `grafana_list_dbo11y_instances` | List the database instances monitored by Grafana Database Observability — MySQL and PostgreSQL on AWS RDS, Aurora, Azure Database and Google Cloud SQL, or self-managed. |
| `grafana_list_dbo11y_recommendations` | List the recommendations Grafana Database Observability raises about monitored database instances: what fired, on which instance (and query), how severe it is, whether it is still firing, and when. |
| `grafana_list_dbo11y_top_queries` | List an instance's statements ranked by database load (db_load, the average number of sessions executing each statement), from Grafana Database Observability. |
| `grafana_list_graphite_metrics` | Discover available metric paths in a Graphite datasource by browsing the metric tree. |
| `grafana_list_graphite_tags` | List available tag names in a Graphite datasource that uses tag-based metrics. |
| `grafana_list_incident_custom_fields` | List the custom fields configured for Grafana incidents, including their type and, for select fields, the options that may be chosen. |
| `grafana_list_incidents` | List Grafana incidents. |
| `grafana_list_loki_label_names` | Lists all available label/field names (keys) found in logs within a specified Loki or VictoriaLogs datasource and time range. |
| `grafana_list_loki_label_values` | Retrieves all unique values associated with a specific `labelName` within a Loki or VictoriaLogs datasource and time range. |
| `grafana_list_notebooks` | List Grafana notebooks with their UID, title, tags, cell count and URL. |
| `grafana_list_oncall_schedules` | List Grafana OnCall schedules, optionally filtering by team ID. |
| `grafana_list_oncall_teams` | List teams configured in Grafana OnCall. |
| `grafana_list_oncall_users` | List users from Grafana OnCall. |
| `grafana_list_prometheus_label_names` | List label names in a PromQL-compatible datasource (Prometheus, Thanos, Mimir, Cloud Monitoring, etc. |
| `grafana_list_prometheus_label_values` | Gets the values for a specific label name in a PromQL-compatible datasource (Prometheus, Thanos, Mimir, Cloud Monitoring, etc. |
| `grafana_list_prometheus_metric_metadata` | List Prometheus metric metadata. |
| `grafana_list_prometheus_metric_names` | Lists metric names in a PromQL-compatible datasource (Prometheus, Thanos, Mimir, Cloud Monitoring, etc. |
| `grafana_list_provisioning_repositories` | List provisioning repositories (e. |
| `grafana_list_pyroscope_label_names` | Lists all available label names (keys) found in profiles within a specified Pyroscope datasource, time range, and optional label matchers. |
| `grafana_list_pyroscope_label_values` | Lists all available label values for a particular label name found in profiles within a specified Pyroscope datasource, time range, and optional label matchers. |
| `grafana_list_pyroscope_profile_types` | Lists all available profile types available in a specified Pyroscope datasource and time range. |
| `grafana_list_snapshots` | List Grafana dashboard snapshots with optional query and result limit filters. |
| `grafana_list_sql_databases` | List databases, schemas, or catalogs. |
| `grafana_list_sql_tables` | List SQL tables and available metadata. |
| `grafana_list_team_roles` | List all roles assigned to one or more teams. |
| `grafana_list_teams` | Search for Grafana teams by a query string. |
| `grafana_list_tempo_attribute_names` | List available attribute names for TraceQL queries. |
| `grafana_list_tempo_attribute_values` | List values for a fully scoped attribute name (e. |
| `grafana_list_user_roles` | List all roles assigned to one or more users. |
| `grafana_list_users_by_org` | List users in the Grafana organization, optionally filtered by a search query. |
| `grafana_query_azure_log_analytics` | Run a KQL query against Azure Log Analytics workspaces through an Azure Monitor datasource. |
| `grafana_query_azure_monitor_metrics` | Query one metric for one Azure resource through a Grafana Azure Monitor datasource. |
| `grafana_query_azure_resource_graph` | Run an Azure Resource Graph KQL query through an Azure Monitor datasource to inventory Azure resources and their current state. |
| `grafana_query_cloud_logging` | Query logs from a Google Cloud Logging datasource using the Cloud Logging query language. |
| `grafana_query_cloudwatch` | Query AWS CloudWatch metrics via Grafana. |
| `grafana_query_cloudwatch_logs` | Run a CloudWatch Logs Insights query against one or more log groups via Grafana and return the result rows. |
| `grafana_query_elasticsearch` | Executes a search query against an Elasticsearch or OpenSearch datasource and retrieves matching documents. |
| `grafana_query_graphite` | Executes a Graphite render API query against a Graphite datasource and returns matching metric series with their datapoints. |
| `grafana_query_graphite_density` | Analyses metric data density for one or more Graphite series over a time window. |
| `grafana_query_influxdb` | Query an InfluxDB datasource via Grafana. |
| `grafana_query_loki_logs` | Executes a log query against a Loki or VictoriaLogs datasource and returns matching log entries (or metric samples on Loki). |
| `grafana_query_loki_patterns` | Retrieves detected log patterns from a Loki datasource for a given stream selector and time range. |
| `grafana_query_loki_stats` | Retrieves index-level statistics about log streams matching a given selector within a Loki or VictoriaLogs datasource and time range. |
| `grafana_query_prometheus` | Query a PromQL-compatible datasource (Prometheus, Thanos, Mimir, Cloud Monitoring, etc. |
| `grafana_query_prometheus_histogram` | Query Prometheus histogram percentiles from classic histogram '_bucket' series. |
| `grafana_query_pyroscope` | Unified Pyroscope query tool for fetching profiles or metrics from Pyroscope. |
| `grafana_query_quickwit` | Executes a search query against a Quickwit datasource and retrieves matching documents. |
| `grafana_query_sql` | Query ClickHouse, Snowflake, Athena, MySQL, PostgreSQL, MSSQL, or BigQuery via Grafana. |
| `grafana_query_tempo_exceptions` | Group exception messages on error spans by service, type and message, as the Traces Drilldown Exceptions tab does. |
| `grafana_query_tempo_metrics` | Compute trace-derived metrics using a TraceQL metrics query. |
| `grafana_render_grafana_app` | Run a query tool and display its result in the interactive Grafana App. |
| `grafana_render_notebook_pdf` | Export a Grafana notebook as a PDF, the way the notebook's UI export does: the page is rendered by Grafana's image renderer and returned as an embedded application/pdf resource. |
| `grafana_run_panel_query` | Executes one or more dashboard panel queries with optional time range and variable overrides. |
| `grafana_search_dashboards` | Search Grafana dashboards by query and/or folderUid, folderPath, tag, and starred. |
| `grafana_search_docs` | Search Grafana documentation. |
| `grafana_search_folders` | Search for Grafana folders by a query string. |
| `grafana_search_notebooks` | Search Grafana notebooks by title text. |
| `grafana_search_plugin_information` | Search the Grafana plugin catalog by keyword, purpose, or partial name (e. |
| `grafana_search_tempo_traces` | Search for traces using TraceQL queries. |
| `grafana_search_xray_traces` | Search AWS X-Ray traces through an X-Ray datasource with an X-Ray filter expression. |
| `grafana_suggest_loki_alloy_label_config` | Generates an Alloy loki. |
| `grafana_update_alert_group` | Update the state of a Grafana OnCall alert group: acknowledge, unacknowledge, resolve, or unresolve it by ID. |
| `grafana_update_annotation` | Updates the provided properties of an annotation by ID. |
| `grafana_update_dashboard` | Create or update a dashboard. |
| `grafana_update_datasource` | Update non-secret datasource fields by UID in two steps. |
| `grafana_update_incident` | Update an existing Grafana incident by ID. |
| `grafana_update_notebook` | Update a Grafana notebook by replacing its spec. |
| `grafana_user_info` | Get information about the current Grafana identity: login, email, name, whether it is a Grafana (server) admin, the current organization, and the organizations it can access (with roles). |
| `grafana_validate_provisioning_file` | Validate a file in a provisioning repository at a given branch or commit by dry-run applying it. |
| `handshake` | Local readiness check: upstream binary, instance URL and token. |

## Functionality skills

| Skill | Use it to |
|---|---|
| `grafana-metrics-query` | Query metrics from Prometheus, Graphite, CloudWatch and Azure Monitor, and run dashboard panel queries. |
| `grafana-logs-query` | Query log streams from Loki, CloudWatch Logs, Cloud Logging, Azure Log Analytics, Elasticsearch and Quickwit, and audit Loki label strategy. |
| `grafana-traces-and-profiles` | Search, fetch, diff and aggregate traces from Tempo and X-Ray, and query CPU profiles from Pyroscope. |
| `grafana-databases-query` | Query SQL and InfluxDB datasources, inspect database schema, and review database-obey-yourself recommendations and top queries. |
| `grafana-dashboards-work` | Search, read, update and version dashboards; manage folders, snapshots, deep links and panel images. |
| `grafana-alerting-response` | Read and change alert rules, routing, silences and alert groups. |
| `grafana-incident-response` | List, read and update incidents; add activity; manage annotations and read the on-call roster. |
| `grafana-datasource-provisioning` | Inspect and change datasources, validate provisioning files, manage plugins, read RBAC and identity, and reach the documentation and raw API surfaces. |
| `grafana-assistant-and-notebooks` | Drive the assistant, the notebooks and the agent-observability evaluation surfaces, and read query examples and assertions. |

## Where the data lives

- **dashboards**: Dashboard JSON, folders, versions, snapshots and panel queries inside the configured instance, reached through the dashboard and folder tools.
- **alerts**: Alert rules, routing trees, silences and alert groups inside the configured instance, reached through the alerting tools.
- **incidents**: Incidents, incident activity, on-call shifts, teams and annotations inside the configured instance, reached through the incident and on-call tools.
- **datasources**: Datasource configurations, provisioning repositories, plugins and RBAC inside the configured instance, reached through the provisioning and admin tools.
- **observability_data**: Metrics, logs, traces, profiles and database rows behind the instance's datasources, reached through the query tools; the instance stays the only door.
- **notebooks**: Assistant conversations, notebooks, generations and evaluation artifacts inside the configured instance, reached through the assistant and notebook tools.

## Error recovery

| Symptom | Likely cause | Fix |
|---|---|---|
| `handshake` returns `ready: false` | The binary is missing, the instance URL is unreachable, or the token is unset or rejected | Follow the payload hint: install the `mcp-grafana` binary, fix `GRAFANA_URL`, or rotate the service-account token in `GRAFANA_MCP_API_KEY`; then call `handshake` again. |
| `registry_status` shows the `grafana` upstream `unavailable` with `UPSTREAM_SPAWN_FAILED` | The `mcp-grafana` binary is not on the connector's PATH, or the token reference does not resolve | Install the release binary on the connector host and set `GRAFANA_MCP_API_KEY` on the connector process, then call `registry_status` again. |
| No `grafana_*` tools are listed | The `grafana` namespace was deactivated or lazy activation is on | Call `registry_activate` with the namespace `grafana`, then list tools again. |
| A write-capable call returns `GRAFANA_WRITES_DISABLED` | The operator write switch is closed (the default) | Report the refusal to the operator. The operator sets `GRAFANA_MCP_ALLOW_WRITES=1` on the connector process and restarts it; then repeat the call with `confirm: true`. Never retry past the refusal on your own. |
| A write-capable call returns a confirmation refusal | The call carried no `confirm: true` and the client could not answer an elicitation | Repeat the exact call with `confirm: true` after the operator approved it. |
| A tool call returns 401 or 403 from the instance | The service-account token expired, was revoked, or lacks the needed RBAC role | Rotate the token in `GRAFANA_MCP_API_KEY` or ask the instance admin to widen the service-account role; then call `handshake` again. |
| `registry_status` shows the `grafana` upstream `drifted` | The upstream catalog changed under the committed snapshot pin | The operator refreshes the snapshot (`scripts/generate_grafana_content.py --refresh`), re-renders (`--write`) and re-checks (`--check`, `--live`) before landing; the surface keeps serving meanwhile. |
