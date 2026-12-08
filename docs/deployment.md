# Deployment

## Local (default)

The connector serves stdio and starts the local `mcp-grafana` binary as a
pooled stdio child on first use. One MCP client entry (see
`mcp_config.json`) is the whole deployment.

## Remote HTTP overlay

When a host serves the upstream's surface over streamable HTTP, an
operator overlay switches the declaration:

```toml
# named by SCION_UPSTREAMS_FILE
[[upstream]]
name = "grafana"
kind = "http"
url = "https://<host>/mcp"
credential = "env://GRAFANA_MCP_API_KEY"   # a secret reference, never a value
tls_profile = "default"
```

A working example with an unresolvable placeholder domain ships at
`docs/upstreams.example.toml`. A literal credential in the overlay
refuses the whole overlay (`UPSTREAM_DECL_INVALID`); the connector
declarations keep serving.

## Fleet (Arbora)

The connector registers once under the fleet name `grafana-mcp`; the
`grafana` group is what the gateway loads and unloads, using the
`scion/upstream` metadata on every proxied tool. `registry_status` and
the `connector://upstreams` resource expose the upstream health for
readiness.

## Snapshot discipline

After every upstream update:

```sh
handshake                                           # the connector-native readiness tool
uv run python scripts/generate_grafana_content.py --refresh   # new snapshot
uv run python scripts/generate_grafana_content.py --write     # regenerate content
uv run python scripts/generate_grafana_content.py --check     # drift gate
uv run python scripts/generate_grafana_content.py --live      # live gate
```

Commit the refreshed snapshot and regenerated content together, with the
`Spec:` trailer of the content spec.

## Serving transports

`grafana-mcp` serves stdio by default and streamable HTTP on request:

```sh
grafana-mcp --transport streamable-http --host 127.0.0.1 --port 8000
```

Keep the instance token grants in mind: the service-account token grants
whatever RBAC role the service account holds, so a networked server must
sit behind the operator's authenticated ingress, and the write switch
(`GRAFANA_MCP_ALLOW_WRITES=1`) belongs only to the process that should
accept confirmed writes.
