# CONN-GRAFANA-MCP — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R001 description`. Order is producer first.

- [ ] T001 [US1] CONN-GRAFANA-MCP-R001 Declare the Grafana stdio upstream: command, full-catalog arguments, secret reference, empty sandbox grant, environment whitelist.
- [ ] T002 [US1] CONN-GRAFANA-MCP-R002 Serve the full proxied surface: namespaced tools, upstream metadata, resource passthrough, committed 142-tool snapshot.
- [ ] T003 [US4] CONN-GRAFANA-MCP-R003 Add the connector-native `handshake` tool: binary, URL reachability, token validity; no protocol traffic while the instance is down.
- [ ] T004 [US2] CONN-GRAFANA-MCP-R004 Hold the credential boundary: reference-only declaration, clean child environment, negative tests for literals, schemas and retired imports.
- [ ] T005 [US2] CONN-GRAFANA-MCP-R005 Add write governance: policy classes, operator switch, `confirm` injection and stripping, confirmation via the SDK helpers, audit log.
- [ ] T006 [US3] CONN-GRAFANA-MCP-R006 Add the drift gates: snapshot refresh, offline byte check, live fingerprint check, runtime drifted state.
- [ ] T007 [US1] CONN-GRAFANA-MCP-R007 Degrade when the upstream is absent: `unavailable` state, server and content keep serving.
- [ ] T008 [US1] CONN-GRAFANA-MCP-R008 Acceptance: the phase-1 gate proves the connector end to end against the fixture.
- [ ] T009 [US3] CONN-GRAFANA-MCP-R009 Render and serve the content tier: router and functionality skills, prompt packs, ontology rollup; all renders refuse unknown tools.
- [ ] T010 [US3] CONN-GRAFANA-MCP-R010 Declare the whole surface: contracts, links, locations, business role, upstream tools and complete agent prompts, rendered from the authored source and the snapshot.
- [x] T011 [US1] CONN-GRAFANA-MCP-R011 Serve the scion-sdk 0.17 line: move the pin, relock, and bind the test.
- [ ] T012 [US1] CONN-GRAFANA-MCP-R012 Serve the surface through the package aggregator: keep the declaration module as the re-export, keep the served surface byte-identical and bind the differential test.
- [x] T013 [US1] CONN-GRAFANA-MCP-R013 Emit the service-slo-link reference edge for dashboards: declare the source, declare the property in the generator, regenerate, and bind the tests.
- [ ] T014 [US1] CONN-GRAFANA-MCP-R014 Commit the narration source (docs/video/script.json + scene.json) and the scene content digest record.
- [ ] T015 [US1] CONN-GRAFANA-MCP-R015 Bind the contract test, embed the video by release asset URL in README.md and keep the digest record in step with the sources.
