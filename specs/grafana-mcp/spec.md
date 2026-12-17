# CONN-GRAFANA-MCP — The Grafana upstream registry

## Outcome

One governed MCP facade for a live Grafana instance. The connector proxies the first-party upstream server `mcp-grafana` under the namespace `grafana`, serves its full catalog, holds the packaged content tier against drift, and refuses every write-capable tool unless the operator opens the switch and the caller confirms the call.

## Scope and owner

The `grafana-mcp` repository owns the Grafana integration: the upstream declaration, the readiness probe, the write governance, the credential boundary and the packaged content.
The shared connector SDK owns the registry, the child pool, the namespacing, the drift state machine and the content serving.
The upstream owns every Grafana API call; this connector never opens a second client to Grafana.

Component: Connector integration
References: [Connector SDK](https://github.com/Knuckles-Team/scion-sdk)
Code: ../../grafana_mcp/upstreams.py ../../grafana_mcp/__init__.py ../../grafana_mcp/mcp_server.py ../../grafana_mcp/mcp/__init__.py ../../grafana_mcp/governance.py ../../grafana_mcp/content_gen/sources.py ../../tests/test_upstream_declarations.py ../../tests/test_tool_budget.py ../../tests/test_handshake.py ../../tests/test_credential_boundary.py ../../tests/test_governance.py ../../tests/test_drift.py ../../tests/test_content_drift.py ../../tests/test_local_mode.py ../../tests/test_phase1_gate.py ../../tests/test_content_quality.py ../../tests/test_content_surfaces.py ../../tests/test_ontology_rollup.py ../../scripts/generate_grafana_content.py

## Non-goals

This specification grants no service access, no credential creation and no deployment permission.
The connector implements no Grafana API client, no policy engine and no storage.
It never bypasses TLS verification and never accepts a credential as a tool argument.

## Why a new spec

Search: `git grep -n "upstream\|mcp-grafana\|stdio" -- specs` in this repository returns no match; the source tree is newly generated and holds no prior capability specification.
No other specification owns the Grafana upstream integration.
This spec is the owning change for the capability.

## User Scenarios & Testing

### User Story 1 - Operate Grafana through one door (Priority: P1)

An agent works with a live Grafana instance through the connector's namespaced surface. Every catalog tool answers as `grafana_<tool>`; the packaged skills, prompts and ontology serve alongside.

**Given** the upstream binary is on the connector host's PATH and a Grafana instance answers the configured URL, **When** the agent lists tools and calls a read tool, **Then** the full catalog appears namespaced and the read result passes through unaltered.

### User Story 2 - Writes stay gated until opened (Priority: P1)

An operator keeps every write-capable tool closed. The agent cannot change dashboards, alerts, incidents or plugins by accident or by prompt injection.

**Given** the operator switch `GRAFANA_MCP_ALLOW_WRITES` is unset or `0`, **When** the agent calls any tool the upstream does not annotate read-only, **Then** the call returns an actionable refusal payload and the upstream child receives nothing.

### User Story 3 - Drift is caught before content ships stale (Priority: P2)

An owner refreshes the committed tool snapshot after an upstream update. The offline gate proves rendered bytes; the live gate proves each tool fingerprint; a runtime mismatch marks the namespace `drifted` while the server keeps serving.

**Given** the upstream binary is available on a check host, **When** `scripts/generate_grafana_content.py --live` runs against a changed catalog, **Then** the gate reports `CONTENT_SNAPSHOT_STALE` with the changed and new tool names and exits non-zero.

### User Story 4 - Readiness is answered locally (Priority: P2)

An agent checks readiness before the first call. The answer is local and bounded; a Grafana that is down yields actionable text, never a protocol failure.

**Given** the connector is serving, **When** the agent calls `handshake`, **Then** the tool reports binary presence, URL reachability and token validity, and makes no API request while the instance is unreachable.

### Edge Cases

- The binary is missing from PATH: the namespace reads `Backoff` (the SDK lifecycle state) with the SDK spawn refusal code; the registry, the native tool and the content keep serving.
- Grafana is down: the bounded TCP probe fails; no HTTP request is attempted; the hint names the configured URL.
- The token is missing or invalid: `handshake` reports it; the child spawn refuses when the reference cannot resolve.
- A write arrives without confirmation: the refusal payload names the `confirm` parameter; a client without elicitation support is never sent an input request it cannot answer.
- A read arrives with `confirm`: the parameter is stripped; the read runs directly.
- The upstream drifts: the namespace reports `Degraded` with the reason `drifted` under the `warn` policy; the surface stays up.
- The client lists before any call: the injected `confirm` parameter appears on gated tool schemas only.

## Requirements

See [requirements.md](requirements.md), [plan.md](plan.md), and [test-spec.md](test-spec.md).

| Label | Rows | Design | Tasks | Tests |
|---|---|---|---|---|
| FR-001 | `CONN-GRAFANA-MCP-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-GRAFANA-MCP-R002` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-003 | `CONN-GRAFANA-MCP-R003` | [plan.md](plan.md) | T-003 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-GRAFANA-MCP-R004` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-GRAFANA-MCP-R005` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-GRAFANA-MCP-R006` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |
| FR-007 | `CONN-GRAFANA-MCP-R007` | [plan.md](plan.md) | T-007 | [test-spec.md](test-spec.md) |
| FR-008 | `CONN-GRAFANA-MCP-R008` | [plan.md](plan.md) | T-008 | [test-spec.md](test-spec.md) |
| FR-009 | `CONN-GRAFANA-MCP-R009` | [plan.md](plan.md) | T-009 | [test-spec.md](test-spec.md) |
| FR-010 | `CONN-GRAFANA-MCP-R010` | [plan.md](plan.md) | T-010 | [test-spec.md](test-spec.md) |
| FR-001 | `CONN-GRAFANA-MCP-R014` | [plan.md](plan.md) | T-011 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-GRAFANA-MCP-R015` | [plan.md](plan.md) | T-012 | [test-spec.md](test-spec.md) |
| FR-003 | `CONN-GRAFANA-MCP-R016` | [plan.md](plan.md) | T-013 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-GRAFANA-MCP-R017` | [plan.md](plan.md) | T-014 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-GRAFANA-MCP-R018` | [plan.md](plan.md) | T-015 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-GRAFANA-MCP-R019` | [plan.md](plan.md) | T-016 | [test-spec.md](test-spec.md) |
| FR-007 | `CONN-GRAFANA-MCP-R020` | [plan.md](plan.md) | T-017 | [test-spec.md](test-spec.md) |
| FR-008 | `CONN-GRAFANA-MCP-R021` | [plan.md](plan.md) | T-018 | [test-spec.md](test-spec.md) |
| FR-009 | `CONN-GRAFANA-MCP-R022` | [plan.md](plan.md) | T-019 | [test-spec.md](test-spec.md) |
| FR-010 | `CONN-GRAFANA-MCP-R023` | [plan.md](plan.md) | T-020 | [test-spec.md](test-spec.md) |
| FR-011 | `CONN-GRAFANA-MCP-R024` | [plan.md](plan.md) | T-021 | [test-spec.md](test-spec.md) |

## Success Criteria

- SC-001: The first tool list against the target release holds exactly the catalog count plus the registry tools and the native tool; every proxied name carries the `grafana_` prefix and the upstream metadata. (`CONN-GRAFANA-MCP-R002`)
- SC-002: With the switch closed, zero write-capable calls reach the upstream child; with the switch open, zero write-capable calls reach it without an accepted confirmation. (`CONN-GRAFANA-MCP-R005`)
- SC-003: A stale snapshot fails the live gate with a named stale list; a rendered-byte mismatch fails the offline gate. (`CONN-GRAFANA-MCP-R006`)
- SC-004: No committed file holds a credential value; the declaration holds one secret reference and no literal. (`CONN-GRAFANA-MCP-R004`)
- SC-005: `handshake` answers within the bounded probe window and never raises, with or without a live instance. (`CONN-GRAFANA-MCP-R003`)

## Assumptions

- A-1: The target upstream release is `mcp-grafana` v2.5.0; its full catalog is 142 tools across 39 categories. Status: resolved-by-fact `content/snapshots/grafana.tools.json` (release evidence in [research.md](research.md)).
- A-2: The instance credential is a Grafana service-account token supplied to the connector process as `GRAFANA_MCP_API_KEY`. Status: decided D-1. Decision: the token crosses into the child only through the declared secret reference.
- A-3: The instance URL is non-secret configuration supplied as `GRAFANA_URL`; the upstream default is `localhost:3000`. Status: resolved-by-fact upstream `mcpgrafana.go` constant `defaultGrafanaHost`.
- A-4: A tool is write-capable exactly when the upstream does not annotate it `readOnlyHint: true`; the gated set is the 31 non-read-only tools of the target release. Status: resolved-by-fact annotation survey recorded in [research.md](research.md).

## Cross-connector use cases

### CQ-1 Which dashboards watch each business service?

Joins Dashboard from grafana-mcp with CmdbBusinessService from servicenow-api and FactSheet from leanix-agent.

- Join keys: the shared service key `service:{name}` of the service-slo-link contract; the business service name is the anchor and the dashboard folder title is the reference.
- OWL: `grafana:observesService` is a sub-property of `core:observesService` with domain `Dashboard` and range `core:LinkKey`; the engine derives the join over `hasLinkKey`.
- SHACL: each Dashboard has at most one observesService per folder; the key matches `service:[a-z0-9-]+`.
- UQL: match (s:CmdbBusinessService)-[:hasLinkKey]->(k:LinkKey)<-[:observesService]-(d:Dashboard) return s.name, d.title

### CQ-2 Which services have a dashboard but no uptime monitor?

Joins Dashboard from grafana-mcp with UptimeMonitor from uptime-kuma-agent and Deployment from container-manager-mcp.

- Join keys: the shared service key `service:{name}`; the deployment service name is the anchor.
- OWL: `core:observesService` is derived over the key for both observing classes; a service with no UptimeMonitor reference is the open case.
- SHACL: a key node has a contract and a key property, both strings, and at least one anchor.
- UQL: match (p:Deployment)-[:hasLinkKey]->(k:LinkKey)<-[:observesService]-(d:Dashboard) where not exists ((m:UptimeMonitor)-[:observesService]->(k)) return p.name

### CQ-3 Which dashboards and traces describe the same service?

Joins Dashboard from grafana-mcp with Trace from langfuse-agent and FactSheet from leanix-agent.

- Join keys: the shared service key `service:{name}`; the fact sheet name is the anchor.
- OWL: `core:observesService` links each observing record to the same key node as the fact sheet.
- SHACL: a dashboard folder title that is no service name emits no key edge.
- UQL: match (f:FactSheet)-[:hasLinkKey]->(k:LinkKey)<-[:observesService]-(d:Dashboard), (k)<-[:observesService]-(t:Trace) return f.name, d.title, count(t)
