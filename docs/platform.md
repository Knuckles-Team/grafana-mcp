# Backing platform — Grafana

`grafana-mcp` integrates the first-party `mcp-grafana` upstream against a
running Grafana instance. Provision two things before serving:

1. **The upstream binary.** Install the `mcp-grafana` release binary on
   the connector host's PATH (target release v2.5.0). Verify the release
   archive checksum against the published checksums; the release also
   publishes a signature route. The binary is a single executable with no
   runtime of its own.
2. **The instance credential.** Create a Grafana service account with the
   RBAC role the work requires, mint a token, and supply it to the
   connector process as `GRAFANA_MCP_API_KEY`. The token is secret
   configuration: it never enters a tool argument, a schema, a committed
   file or a log line. Point `GRAFANA_URL` at the instance base URL
   (default `http://localhost:3000`).

The connector never opens a second client to the instance: every Grafana
action goes through an upstream tool. The upstream reports anonymous usage
statistics by default; the connector's declaration opts out on the command
line, so the child never reports regardless of operator environment.

For a container deployment, review a derived image containing the upstream
binary and its required runtime files, then refer to that image by digest.
Avoid projecting unnecessary host directories or credentials into the
container; the credential arrives through the container environment or a
mounted secret, never a committed file.
