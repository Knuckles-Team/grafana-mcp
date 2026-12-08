# CONN-GRAFANA-MCP — Quickstart

Governing spec: [spec.md](spec.md). The served proof is `tests/test_phase1_gate.py::test_phase1_gate`.

## Install and configure

1. Install the package: `uv sync` (or `pip install .`).
2. Put the upstream binary on PATH: install `mcp-grafana` v2.5.0 from its release archive.
3. Set the operator environment on the connector process:
   - `GRAFANA_MCP_API_KEY` — the Grafana service-account token (secret; never a tool argument).
   - `GRAFANA_URL` — the instance URL (non-secret; whitelisted to the child).
   - `GRAFANA_MCP_ALLOW_WRITES` — optional; writes stay refused unless this is `1`.

## Serve

`grafana-mcp` starts the connector over stdio. A client config that works:

```json
{
  "mcpServers": {
    "grafana": {
      "command": "uv",
      "args": ["run", "grafana-mcp"],
      "env": {
        "SCION_UPSTREAMS_INHERIT_ENV": "PATH,HOME,LANG,GRAFANA_URL"
      }
    }
  }
}
```

## Prove it

1. Call `handshake`: `command_found` true, `url_reachable` true, `token_valid` true, `ready` true.
2. Call `registry_status`: the `grafana` namespace reads `ready` with the catalog tool count.
3. List tools: the full catalog appears as `grafana_<tool>`; gated tools carry the `confirm` parameter.
4. Call a read tool: the result passes through unaltered.
5. Call a gated tool without `confirm`: the refusal payload names `confirm`; the child receives nothing.
6. Open the switch (`GRAFANA_MCP_ALLOW_WRITES=1`), restart, and repeat with `confirm: true`: the call passes.

## Run the gates

- Offline content gate: `python scripts/generate_grafana_content.py --check`.
- Test suite: `python -m pytest tests -q`.
- Live drift gate (operator step, needs the binary): `python scripts/generate_grafana_content.py --live`.
- After an upstream update: `--refresh`, then `--write`, then `--check` and `--live` before landing.
