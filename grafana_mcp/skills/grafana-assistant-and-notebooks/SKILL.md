---
name: grafana-assistant-and-notebooks
skill_type: skill
description: >-
  Drive the assistant, the notebooks and the agent-observability evaluation surfaces, and read query examples and assertions. Use when the agent needs the assistant, notebook, generation or evaluation surfaces of the instance. Do NOT use for raw metric or log queries; those live in the query skills.
license: MIT
tags: [grafana, assistant_and_notebooks, mcp]
metadata:
  author: Knuckles-Team
  version: '0.2.0'
---

# Grafana: assistant and notebooks

Drive the assistant, the notebooks and the agent-observability evaluation surfaces, and read query examples and assertions.

## When to use

the agent needs the assistant, notebook, generation or evaluation surfaces of the instance.

## When NOT to use

raw metric or log queries; those live in the query skills.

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
| `grafana_ask_assistant` | Send a message to Grafana Assistant and wait for the full text reply. |
| `grafana_get_query_examples` | Get example queries for a specific datasource type. |
| `grafana_get_assertions` | Get assertion summary for a given entity with its type, name, env, site, namespace, and a time range |
| `grafana_list_notebooks` | List Grafana notebooks with their UID, title, tags, cell count and URL. |
| `grafana_search_notebooks` | Search Grafana notebooks by title text. |
| `grafana_get_notebook_by_uid` | Get a Grafana notebook by its UID. |
| `grafana_create_notebook` | Create a Grafana notebook with a title and optional tags. |
| `grafana_update_notebook` | Update a Grafana notebook by replacing its spec. |
| `grafana_delete_notebook` | Delete a Grafana notebook by its UID. |
| `grafana_render_notebook_pdf` | Export a Grafana notebook as a PDF, the way the notebook's UI export does: the page is rendered by Grafana's image renderer and returned as an embedded application/pdf resource. |
| `grafana_agento11y_manage_agents` | Read the agent catalog of Grafana Agent Observability (the grafana-agento11y-app plugin): which agents send telemetry, what their system prompts and tools are, how their prompt versions evolved, and how each version scored. |
| `grafana_agento11y_manage_conversations` | List, search, and fetch LLM conversations from Grafana Agent Observability (the grafana-agento11y-app plugin). |
| `grafana_agento11y_manage_eval_collections` | Manage the curated conversations of Grafana Agent Observability (the grafana-agento11y-app plugin): bookmark conversations as saved conversations and group them into collections. |
| `grafana_agento11y_manage_eval_rules` | Manage the evaluation rules and guards of Grafana Agent Observability (the grafana-agento11y-app plugin): the configuration that decides when evaluators run. |
| `grafana_agento11y_manage_evaluators` | Manage the evaluator catalog of Grafana Agent Observability (the grafana-agento11y-app plugin): read evaluators, evaluator templates, and the judge model catalog, and create, test, or delete evaluators. |
| `grafana_agento11y_manage_experiments` | Manage the offline experiments of Grafana Agent Observability (the grafana-agento11y-app plugin), their trials, and their scores. |
| `grafana_agento11y_manage_generations` | Fetch a single LLM generation and its evaluation scores from Grafana Agent Observability (the grafana-agento11y-app plugin). |
| `grafana_agento11y_manage_test_suites` | Manage the test suites of Grafana Agent Observability (the grafana-agento11y-app plugin), their versions, and their test cases. |

## Steps

1. **Read the agent catalog and the conversation history first.**
   - Tool: `grafana_agento11y_manage_conversations`
   - Check: The conversations and agents are listed.
2. **Ask the assistant when the question is about the instance itself.**
   - Tool: `grafana_ask_assistant`
   - Arguments:

     ```json
     {"question": "which dashboards cover the payment service?"}
     ```

   - Check: The answer cites the resources it used.
3. **Change notebooks or evaluation artifacts with confirmation; notebook and evaluation writes are write-capable.**
   - Tool: `grafana_update_notebook`
   - Arguments:

     ```json
     {"uid": "<uid>", "confirm": true}
     ```

   - Check: The notebook reads back with the change.

## Error recovery

| Symptom | Likely cause | Fix |
|---|---|---|
| `handshake` returns `ready: false` | The binary is missing, the instance URL is unreachable, or the token is unset or rejected | Follow the payload hint: install the `mcp-grafana` binary, fix `GRAFANA_URL`, or rotate the service-account token in `GRAFANA_MCP_API_KEY`; then call `handshake` again. |
| `registry_status` shows the `grafana` upstream `unavailable` with `UPSTREAM_SPAWN_FAILED` | The `mcp-grafana` binary is not on the connector's PATH, or the token reference does not resolve | Install the release binary on the connector host and set `GRAFANA_MCP_API_KEY` on the connector process, then call `registry_status` again. |
| No `grafana_*` tools are listed | The `grafana` namespace was deactivated or lazy activation is on | Call `registry_activate` with the namespace `grafana`, then list tools again. |

## Related

- Router skill `grafana`; prompt `grafana-assistant_and_notebooks`.
- Refusals are reported to the operator and never retried past the recovery rows above.
