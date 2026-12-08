# grafana-mcp

The Grafana **connector MCP server** built on the shared connector SDK —
a typed proxy of the first-party `mcp-grafana` upstream.

!!! info "Official documentation"
    This site is the canonical reference for `grafana-mcp`, maintained alongside
    every release.

[![PyPI](https://img.shields.io/pypi/v/grafana-mcp)](https://pypi.org/project/grafana-mcp/)
![MCP Server](https://badge.mcpx.dev?type=server 'MCP Server')
[![License](https://img.shields.io/pypi/l/grafana-mcp)](https://github.com/Knuckles-Team/grafana-mcp/blob/main/LICENSE)
[![GitHub](https://img.shields.io/badge/source-GitHub-181717?logo=github)](https://github.com/Knuckles-Team/grafana-mcp)

## Overview

`grafana-mcp` proxies the `mcp-grafana` upstream as a pooled stdio child in
the `grafana` namespace and serves the full 142-tool catalog of the target
release, alongside the packaged skills, prompts and ontology. Every Grafana
interaction stays in the upstream; the connector adds the write gate, the
readiness probe and the drift-held content.

## Explore the documentation

<div class="grid cards" markdown>

- :material-rocket-launch: **[Installation](installation.md)** — pip, source, the upstream binary, and the prebuilt Docker image.
- :material-server-network: **[Deployment](deployment.md)** — run local transports or connect through an authenticated TLS ingress.
- :material-console: **[Usage](usage.md)** — the readiness probe, the namespaced surface, and the write gate.
- :material-database-cog: **[Backing Platform](platform.md)** — provision the upstream binary and the instance credential.
- :material-sitemap: **[Overview](overview.md)** — the proxy surface and architecture.
- :material-graph: **[Concepts](concepts.md)** — the CONCEPT ID registry.

</div>
