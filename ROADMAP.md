# Roadmap

> This is a direction, not a contract. Priorities may change based on user feedback and security findings. The MVP is deliberately small; the roadmap focuses on making it trustworthy before making it broad.

## 0.1 — MVP (current)

- MCP HTTP `/mcp` + stdio.
- 4 tools: `search_context`, `describe_metric`, `query_metric`, `get_entity_profile`.
- Manifest-driven metrics/entities.
- Role/region/clearance/masking/row-limit/deny-list policy.
- SQLite hash-chain audit + `verify-audit`.
- SQLite federation demo (ATTACH DATABASE).
- Demo data + 18 tests + Docker.
- Docs: architecture, security, deployment, contributing.

## 0.2 — Protocol and connector hardening

- MCP conformance tests across hosts; better error mapping.
- Connector interface: timeouts, pagination, rate limits, read-only enforcement.
- PostgreSQL/MySQL connector; REST connector template.
- Manifest JSON Schema + validation CLI.
- Policy simulation CLI/API improvements.
- Structured audit export (JSONL) + retention config.
- Docker hardening (non-root, read-only FS, resource limits).
- `AGENTS.md` at the repo root for human and AI contributors.
- Context Snapshot export/import (manifest, policy summary, provenance, audit anchor; no raw business data by default).
- MCP `resources`/`prompts` minimum surface: `context://manifest`, `context://metric/<name>`, controlled task prompts.
- Host & Agent Registry: registered host/agent types, allowed tools, audit labels, revocation.
- Partner-boundary minimum: separate tenant/token, purpose and time bounds, narrow tool allow-list (design + tests, not a general multi-tenant platform).

## 0.3 — Identity and policy foundations

- OIDC login; token exchange to source-system ACLs.
- Policy versioning/approval/rollback.
- Admin UI (read-only first), audit viewer.
- Per-tenant key isolation for private deployments.
- Clear extension points for enterprise identity/policy add-ons.
- BU peering: group control plane plus BU edges; cross-BU exchange of context packets/aggregates, not raw rows; double-entry audit.
- Federated semantic mapping for cross-BU customer/product/entity keys.
- Context Packet handoff: facts, definitions, provenance, policy, audit anchor, expiry, downstream policy re-check.

## 0.4 — Evidence and reliability foundations

- Audit export (JSONL) + retention config.
- Query budget/circuit breaker; metrics/monitoring.
- Upgrade/rollback/backup/restore drills.
- Connector conformance tests for the open-core interface.
- Clear extension points for evidence, WORM and HA add-ons.

## 1.0 — Production candidate

- Security review/pen test; SBOM/signed images.
- Documented upgrade/rollback/backup/restore.
- Compatibility matrix for at least 3 hosts.
- Reference deployments (private cloud, DMZ, air-gap).
- Stable public protocol and connector interfaces.

## Open-source priorities

1. Make the 5-minute demo reliable on Windows/macOS/Linux.
2. Add host adapters/examples for Claude Desktop, Cursor, VS Code, and generic HTTP/stdio.
3. Grow connector templates (Postgres, MySQL, REST, CSV).
4. Improve docs and translations.
5. Add good-first-issues and a connector certification checklist.
6. Improve context interoperability docs and conformance tests (host consistency, resources, snapshot round-trip).

## Separate commercial work

Some enterprise-specific needs — advanced identity/policy, WORM/evidence, certified connectors, HA/SLA, OEM/white-label and training — may be developed separately. They are not part of this open-core roadmap, and no core capability will be removed to force an upgrade. Details and terms are discussed privately, not published here.

## Explicitly not planned for the open core

- Becoming an AI workbench/chat UI.
- A general-purpose data warehouse/ETL.
- A full data catalog/governance platform.
- Model training/routing.
- “Single enterprise database”.

## How priorities are decided

- Security and correctness first.
- Real deployment blockers next.
- Community demand next.
- “Nice to have” last.

See [GOVERNANCE.md](GOVERNANCE.md).
