# Concept Registry — grafana-mcp

> **Prefix**: `CONCEPT:GRAFANA-*`
> **Version**: 0.1.0

---

## Project-Specific Concepts

| Concept ID | Name | Description |
|------------|------|-------------|
| `CONCEPT:GRAFANA-001` | Upstream Proxy Surface | The first-party Grafana upstream served as a pooled stdio child; its full catalog appears namespaced `grafana_*` with upstream metadata, and resources pass through unmodified. |
| `CONCEPT:GRAFANA-002` | Write Governance | Tools the upstream does not annotate read-only gate behind the operator switch and an explicit per-call confirmation; reads run directly and a stray confirmation is stripped. |
| `CONCEPT:GRAFANA-003` | Credential Boundary | The service-account token crosses into the child only as a declared secret reference resolved server-side; never a tool argument, schema field or committed value. |
| `CONCEPT:GRAFANA-004` | Drift-Held Content | The committed tool snapshot, the byte-checked renders and the live fingerprint gate keep the content tier honest; a runtime mismatch reports `drifted` while serving continues. |

## Cross-Project References

None: this package defines its own concepts and depends only on the
published connector SDK.
