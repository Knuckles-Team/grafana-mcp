# Usage

`grafana-mcp` serves the proxied Grafana surface over MCP. This page
covers the readiness probe, the namespaced catalog, the write gate and the
content surfaces.

## As an MCP server

Run `grafana-mcp` (stdio by default), or
`grafana-mcp --transport streamable-http --host 127.0.0.1 --port 8000`.

### Readiness first

Call `handshake` before the first `grafana_*` call. It reports, without
ever raising:

- `command_found` — the upstream binary is on the connector PATH;
- `url_reachable` — the instance at `GRAFANA_URL` answered a bounded TCP
  probe; no HTTP request is made while it is down;
- `token_configured` / `token_valid` — the service-account token state
  from the instance's own user route;
- `hint` — the fix when any piece is missing.

### The namespaced surface

Every upstream tool is served as `grafana_<tool>` with the `scion/upstream`
metadata and the `ns:grafana` tag. The declaration enables all 39 upstream
categories: the full catalog of the target release. Upstream resources and
prompts pass through unmodified. The SDK registry tools
(`registry_list_namespaces`, `registry_activate`, `registry_deactivate`,
`registry_status`) manage the namespace.

### The write gate

Tools the upstream does not annotate read-only are write-capable (31 at
the target release). They list a `confirm` boolean parameter:

- **Switch closed (default):** every gated call returns an actionable
  refusal payload naming `GRAFANA_MCP_ALLOW_WRITES`; the child receives
  nothing.
- **Switch open:** a gated call needs `confirm=true` on the very call (or
  an accepted elicitation round trip). The confirmation is stripped before
  dispatch, so the child never sees it.

Read tools run directly; a stray `confirm` on a read is stripped, never
forwarded. Never retry past a refusal.

### Credentials

The service-account token is supplied to the connector process as
`GRAFANA_MCP_API_KEY` and crosses to the child only through the declared
secret reference. It is never a tool argument, never in a schema, and
never committed. The instance URL is non-secret configuration (`GRAFANA_URL`)
whitelisted to the child.

## Content surfaces

The packaged router skill `grafana` (listing every catalog tool), the nine
functionality skills, the prompt packs (`grafana-<functionality>`,
`grafana-operator`, `grafana-sre_oncall`) and the ontology rollup are
served by the SDK from the package content directories, rendered purely
from the authored source and the committed tool snapshot.

## As a Python adapter

```python
from grafana_mcp.mcp_server import build_server

server = build_server(command_args=[])
# serve or test `server` like any FastMCP server
```

## The drift gates

```bash
uv run python scripts/generate_grafana_content.py --check   # offline bytes gate
uv run python scripts/generate_grafana_content.py --live    # live fingerprint gate
uv run python scripts/generate_grafana_content.py --refresh --timeout 60
uv run python scripts/generate_grafana_content.py --write
```

After an upstream update: refresh the snapshot, re-render the content,
then `--check` and `--live` before landing. A runtime mismatch marks the
namespace `drifted` while the server keeps serving.
