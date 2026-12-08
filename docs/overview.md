# grafana-mcp — Concept Overview

> **Category**: Integration | **Ecosystem Role**: MCP Server
> Built on [`scion-sdk`](https://github.com/Knuckles-Team/scion-sdk).

## Description

The Grafana connector MCP server: a governed proxy of the first-party
`mcp-grafana` upstream, with the packaged Grafana skills, prompts and
ontology served alongside.

## Architecture

This project follows the standardized connector pattern:

- **Proxy, do not reimplement**: one declared stdio upstream in the
  `grafana` namespace; the connector SDK owns the registry, the child pool,
  the health, the namespacing and the drift state.
- **Write governance**: every tool the upstream does not annotate
  read-only gates behind the operator switch and an explicit per-call
  `confirm`; read tools run directly.
- **Readiness probe**: the connector-native `handshake` tool answers
  locally with bounded probes; no protocol traffic while the instance is
  down.
- **Drift-held content**: a committed tool snapshot, byte-checked renders
  and a live fingerprint gate keep the content tier honest.

## Concept Registry

This project defines its own concepts; the registry lives in
[`concepts.md`](concepts.md): the upstream proxy surface, write
governance, the credential boundary and the drift-held content tier.
