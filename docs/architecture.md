# Connector architecture

The `grafana-mcp` package owns the upstream declaration, the write gate,
the readiness probe and the content renderers. The
[shared connector SDK](https://github.com/Knuckles-Team/scion-sdk) owns the
registry, the child pool, the health, the namespacing, the activation and
the drift state.

```mermaid
flowchart LR
    Caller[Authorized caller] --> Server[MCP server]
    Server --> Governance[Write-governance middleware]
    Governance --> Registry[SDK upstream registry]
    Registry --> Child[mcp-grafana stdio child]
    Child --> Instance[Grafana instance]
    Decl[Declaration: args, secret reference, sandbox] --> Registry
    Token[Service-account token env reference] --> Child
    Content[Packaged skills prompts ontology] --> Server
    Snapshot[Committed tool snapshot] --> Gates[Refresh / check / live drift gates]
    Gates --> Content
```

## Source and verification map

| Boundary | Source | Verification target |
|---|---|---|
| Upstream declaration | `grafana_mcp/upstreams.py` | `tests/test_upstream_declarations.py` |
| Proxied surface and resources | SDK registry via `grafana_mcp/__init__.py` | `tests/test_tool_budget.py` |
| Readiness probe | `grafana_mcp/mcp/__init__.py` | `tests/test_handshake.py` |
| Credential boundary | `grafana_mcp/upstreams.py` + SDK spawn path | `tests/test_credential_boundary.py` |
| Write governance | `grafana_mcp/governance.py` | `tests/test_governance.py` |
| Drift gates | `scripts/generate_grafana_content.py` + SDK drift state | `tests/test_drift.py`, `tests/test_content_drift.py` |
| Degradation | SDK pool + `grafana_mcp/__init__.py` readiness | `tests/test_local_mode.py` |
| End-to-end gate | whole connector against the fixture | `tests/test_phase1_gate.py` |
| Content tier | `grafana_mcp/content_gen/` | `tests/test_content_quality.py`, `tests/test_content_surfaces.py`, `tests/test_ontology_rollup.py` |

The [capability specification](https://github.com/Knuckles-Team/grafana-mcp/blob/main/specs/grafana-mcp/spec.md)
defines the behavior and acceptance targets.
The [delivery dashboard](https://knuckles-team.github.io/grafana-mcp/spec-delivery/)
shows source-backed records, code mappings, and declared relationships.

A green suite proves the fixture boundary contract, not live service
behavior, published artifacts, or deployed operation. The live drift gate
(`--live`) is the operator step against the release binary.
