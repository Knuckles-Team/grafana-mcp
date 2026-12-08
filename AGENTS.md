# Grafana MCP connector engineering contract

<!-- agent-contract:start -->
## Agent contract

Tool-neutral rules for any AI agent or human working in this repository. This
block is maintained by the fleet standard; edit outside the markers.

- **Owner boundary:** this repository owns one external system's calls,
  mappings and MCP tools (spec prefix `CONN-GRAFANA-MCP-`); it depends
  on the connector SDK only. The external system is the first-party
  `mcp-grafana` upstream. Feature routing across
  repositories: [ecosystem boundaries](https://github.com/Knuckles-Team/pipelines/blob/main/reference/ecosystem-boundaries.md).
- **Setup:** run `scripts/bootstrap.sh`. It is idempotent and
  non-interactive: it pins uv and Python, syncs the locked environment,
  installs the git hooks and prints the gate command.
- **Gates:** `uvx pre-commit run --all-files` must pass before you push. Do
  not bypass hooks to get green.
- **Commits:** one logical change per commit with a `Spec: <ID>` trailer
  (or `Spec: none (<reason>)`), plus a `Co-Authored-By:` trailer naming the
  assisting agent. Stage explicit paths only; never `git add -A` or
  `git add .`. Use your own configured Git identity, never a tool or bot
  name.
- **Org rules:** [organization AGENTS.md](https://github.com/Knuckles-Team/.github/blob/main/AGENTS.md).
<!-- agent-contract:end -->

## Architecture

`grafana_mcp/upstreams.py` owns the one upstream declaration and the
package's only environment reads; `grafana_mcp/governance.py` owns the
write gate; the connector SDK owns the registry, the pool, the health, the
namespacing, the activation and the drift state. `grafana_mcp/mcp/` owns
the connector-native tool (`handshake`); `grafana_mcp/content_gen/`
renders the packaged skills, ontology and prompts from the authored source
and the committed tool snapshot. The SDK owns server policy, content
publication and fleet registration.

All Grafana interaction stays in the upstream: the connector never opens a
second client to the instance, never accepts a credential as a tool
argument and never bypasses TLS verification.

## Setup and commands

Use the repository's locked environment. Install its declared test
dependencies and pre-commit before running `pre-commit run --all-files` and
`pytest -q`. The shared pipelines hooks own scanner versions and gate
policy; provision those tools through the approved development
environment, never a hook-time installer.

## Development rules

Keep configuration as operator-provided references. Do not generate
credentials, commit resolved secrets, bypass failing gates, or infer
publication/deployment permission from a scaffolding request. Test real
contract behavior with the fixture upstream at the outbound boundary. A
tool fingerprint is not release certification. The tool names in
`content/snapshots/grafana.tools.json` are upstream names; the renderers
add the namespace prefix. Refresh the snapshot with
`scripts/generate_grafana_content.py --refresh` after every upstream
update, then `--check` and `--live` before landing. Write-capable tools
stay gated: the operator switch plus an explicit per-call confirmation,
never a silent default.

## Documentation and delivery

[README.md](README.md) contains install/start instructions; [docs/](docs/index.md)
contains usage and constraints. Keep both synchronized with code and
examples. Follow the current shared pipelines spec standard for
requirement bundles and its generators for status and the delivery
dashboard; do not hand-maintain status.

## Branching and isolation

Use a distinct topic branch and real Git worktree. Stage reviewed paths
only; never stash another session's work or disable verification. Commit,
push, open a PR, merge, publish and deploy each require the applicable
user authorization and checks. Do not automatically merge or remove
worktrees after scaffolding.
