# CONN-GRAFANA-MCP — Research

Governing spec: [spec.md](spec.md). Plan: [plan.md](plan.md).

## Grounding

- Console entry point: `grafana_mcp/mcp_server.py::mcp_server` (planned; the console script `grafana-mcp` binds it).
- Connector declaration: `grafana_mcp/__init__.py::connector` (planned) — carries `upstreams`, `tools`, `readiness`, `extra_registrations`.
- Declaration module: `grafana_mcp/upstreams.py` (planned) — the package's one configuration reader.
- Upstream registry mechanism: SDK `scion_sdk.mcp.upstreams` (pinned dependency `scion-sdk[mcp] >=0.7.1,<0.8`); attach point SDK `scion_sdk/connector/_serve.py::build_server` → `_serve_hooks` → `attach_upstreams`.
- Confirmation helpers: SDK `scion_sdk/mcp/confirmation.py` (`ctx_confirm_destructive`, `confirmation_refusal`, `elicitation_unavailable`) — the existing helper the governance row reuses.
- Secret reference grammar: SDK `scion_sdk/credentials/references.py` (`env://NAME`, `openbao://...`); literal env values refuse with `UPSTREAM_SECRET_LITERAL`.
- Child environment builder: SDK `scion_sdk/mcp/upstreams/stdio.py::build_child_environment` (clean environment: whitelist plus resolved references).
- Fingerprint helper: SDK `scion_sdk/manifest/tool_schema.py::compatibility_fingerprint` — the live gate's comparison.
- Fixture boundary: `tests/fixtures/fake_mcp_grafana.py` (planned), placed on PATH as `mcp-grafana` by `tests/conftest.py`.
- Rows: `CONN-GRAFANA-MCP-R001` … `CONN-GRAFANA-MCP-R009` in [requirements.md](requirements.md).

## Assumptions

- A-1: Target release is v2.5.0. Status: resolved-by-fact release evidence below.
- A-2: Credential is a service-account token in `GRAFANA_MCP_API_KEY`. Status: decided D-1. Decision: server-side reference only.
- A-3: Instance URL is `GRAFANA_URL`, upstream default `localhost:3000`. Status: resolved-by-fact upstream source constant `defaultGrafanaHost`.
- A-4: Write classification follows upstream annotations. Status: resolved-by-fact annotation survey below.
- A-5: The full catalog means all 39 categories (142 tools), not the default-flag subset (81 tools). Status: decided D-2. Decision: the documentation catalog defines the served surface; the default subset is a flag choice, not the catalog.

## Findings

**Release evidence.** The target release is the newest published release of the upstream at build time: tag `v2.5.0`, published 2026-12-02, tag commit `102adbb29e4bd8d57323d8df6f33aaa7d91b01bf`. The Linux x64 release archive's SHA-256 is `2bea698df95be43c5e2210db3f4d085e71a1a4446f3482cbe67e0bc5cc6b1af6`; the extracted binary reports version `2.5.0`. The release publishes per-OS/arch tarballs with a checksums file and a signature route. Run modes: stdio (default), server-sent events, streamable HTTP; packaged as release binaries, a container image and a chart. The `tools/list` surface answers without a live instance; the instance is needed only for data calls.

**Catalog shape.** With all 39 categories enabled the binary lists 142 tools; with its default category set it lists 81; the published documentation table lists 142 rows. The default catalog plus the write-suppression flag lists 64 tools, which identifies 17 write tools in the default set; the full catalog minus its write-suppressed listing identifies 23 write tools. The served surface is the 142-tool catalog (A-5).

**Annotation survey.** Every one of the 142 tools carries MCP annotations. 111 tools are annotated read-only. The 31 non-read-only tools are the 23 the upstream itself suppresses under write suppression, plus five evaluation-management tools, the raw API passthrough, the deep-link generator and the app renderer. The upstream's own suppression set is a strict subset of the annotation-derived set; the connector gates the larger set (A-4), because the raw API passthrough can issue destructive calls while the upstream does not suppress it.

**Credential grammar.** The declaration env grammar accepts only secret references; a literal refuses at validation. The reference `env://GRAFANA_MCP_API_KEY` resolves from the connector process environment at spawn; an unresolvable reference refuses the spawn with the SDK spawn code. Non-secret configuration crosses to the child through the inherit whitelist only.

**Usage statistics.** The upstream reports anonymous usage statistics by default. The command line carries an explicit opt-out argument; the argument overrides the environment knobs, so the child never reports silently regardless of operator environment.

**Transport pinning.** The child is a pooled stdio process. The connector passes no transport flag: stdio is the upstream default and the registry's transport for local declarations.

## Alternatives

- Serve the default-flag catalog (81 tools). Rejected: the published catalog defines the surface; a flag-default subset would hide 61 tools behind an operator flag and break the full-surface contract.
- Gate only the upstream's 23 suppressed write tools. Rejected: the annotation-derived 31-tool set is the conservative boundary; the raw API passthrough is annotated destructive and must gate.
- Pass the instance URL as a declaration env literal. Rejected: the grammar refuses literals; the URL is non-secret configuration and travels the whitelist, keeping one grammar for one boundary.
- Forward upstream elicitation for confirmations without a connector middleware. Rejected: the registry forwards elicitation but injects no confirmation parameter; the operator switch and the visible `confirm` contract need connector-side governance.
- Classify writes from live annotations at call time. Rejected: a call can arrive before any list; the declared frozen map is reviewable in diffs and the subset test binds it to the snapshot.

## Review

Author: grafana-mcp lane agent (build lane).
Reviewer: Knuckles-Team orchestrator (pull-request review; the lane agent is the author and cannot review its own work).

- R-1: The gated set extends past the upstream's own suppression set. Closed by: decided D-3 (research finding: the raw API passthrough is annotated destructive; the conservative set gates it).
- R-2: A literal URL in the declaration would be refused by the SDK grammar. Closed by: `CONN-GRAFANA-MCP-R001` (the URL travels the inherit whitelist).
- R-3: The content tier could drift silently if only the runtime pin were checked. Closed by: `CONN-GRAFANA-MCP-R006` (byte gate plus fingerprint gate).
- R-4: Confirmation could leak to the child as an unknown argument. Closed by: `CONN-GRAFANA-MCP-R005` (the middleware strips `confirm` before dispatch; the fixture test proves the child never sees it).
- The hosting rule and the digest reference implementation are owned in pipelines (PIPE-PAGES-R071): CONN-GRAFANA-MCP-R014 and CONN-GRAFANA-MCP-R015 consume them by reference; this connector commits the scene sources, the digest record and the README embed.
