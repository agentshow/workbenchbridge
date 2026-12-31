# Changelog

All notable changes to this project will be documented here.

## [0.1.4] — 2026-12-31

### Added

- Added `workbenchbridge validate-manifest`, a zero-dependency CLI that reports actionable manifest errors and warnings with exit codes `0`/`1`/`2`.
- Added `config/manifest.schema.json` as an editor and review aid for the semantic contract.

### Changed

- Manifest loading now reports every structural error it finds instead of stopping at the first one. Existing valid manifests load unchanged.

### Documentation

- Added the Glama MCP server listing backlink to the README, without changing the 0.1 scope boundary.
- Marked manifest schema and validation as shipped in the contributor roadmap.

This is a 0.1 MVP patch. It does not claim the broader 0.2.0 hardening scope: structured audit export, connector read-only/timeout enforcement and Docker non-root hardening remain planned.

## [0.1.3] — 2026-12-24

### Added

- Added `scripts/quickstart-smoke.sh`, a POSIX counterpart to the Windows PowerShell quickstart check. It covers version, demo seeding, `/health`, one permitted query, one denied query and audit verification, and stops its own server on success or failure.

### Changed

- README now puts the one-line scope boundary, 5-minute quickstart and Docker demo path above the fold.

### Documentation

- Added a minimum partner onboarding checklist covering purpose, time-bound authorization, read-only surface, independent audit and revocation. It records operational prerequisites only; 0.1 still does not implement partner tenants, automatic expiry or partner-level tool allowlists.
- Quickstart pages now document the Windows and macOS/Linux smoke checks side by side.
- Corrected remaining test-count and version examples in the Chinese README, Chinese quickstart, MVP design and MCP reference to the current 0.1.3 / 24-test-definition baseline.

No runtime behavior changed in this release; the version metadata changed so the repository, tag and release stay consistent.

## [0.1.2] — 2026-12-17

### Added

- `WORKBENCHBRIDGE_HOST` environment override for container deployments.

### Changed

- Docker image now bakes the deterministic demo databases, so a fresh clone can run `docker compose up --build` without a host-side seed step.
- Docker Compose mounts only `config/` read-only and `runtime/` read-write; `examples/` is no longer bind-mounted over the image data.
- English quickstart and Docker deployment docs now include the tested Compose path and expected health/query/audit output.

### Fixed

- `Mcp-Session-Id` is now server-issued and no longer reflects client-supplied header values, closing the CodeQL `py/http-response-splitting` findings in `server.py`.

### Documentation

- Corrected stale “20 tests” wording to 24 test definitions (23 run locally; Compose smoke runs only in CI) across the public baseline pages.
- Context Snapshot review guide for HQ, partner-onboarding and change-review use, including forbidden-content checks, policy inspection and audit-anchor limits.
- Technical report v0.1.2: editorial review, explicit representative use cases, clearer enterprise/product value framing, and Zenodo-only archival plan. The report remains 20 pages and is not peer reviewed.
- Published the technical report on Zenodo: DOI `10.5281/zenodo.25041419` (concept DOI `10.5281/zenodo.25041418`). Report text CC BY 4.0; code Apache-2.0.

## [0.1.1] — 2026-12-09

### Added

- `workbenchbridge snapshot` — export a non-data-bearing Context Snapshot containing the semantic contract, policy roles, logical sources and audit anchor. No rows, tokens or connector paths are included.
- Unit tests that fail if snapshot output contains demo customer data, demo tokens or connector paths.

### Changed

- Public positioning now leads with the enterprise context contract layer + lightweight runtime; multi-host is described as organization-level coexistence and replacement, not an employee switching between workbenches.
- README, product definition and reference docs describe the multi-workbench, multi-business-unit and partner-boundary positioning.
- Data-boundary wording is precise: the bridge does not persist business rows; cross-source joins are bounded in-process work.
- 0.2 now includes a minimal IdP/JWT identity gate before real-data pilots; 0.3 keeps full OIDC and token exchange.
- Roadmap adds host compatibility checks, aggregation suppression and the rule that Context Packet handoff is not an authorization mechanism.
- Public docs keep the repository open-source-focused: license and trademark rules only, without pricing or customer-specific commercial terms.
- Test suite count corrected to 20 tests.

## [0.1.0] — 2026-12-08

### Added

- Initial open-source MVP.
- MCP HTTP endpoint `POST /mcp` and stdio transport.
- Four tools: `search_context`, `describe_metric`, `query_metric`, `get_entity_profile`.
- Enterprise semantic manifest for metrics/entities.
- Role/region/clearance/field-masking/row-limit/deny-list policy.
- SQLite hash-chain audit with `verify-audit`.
- SQLite federation demo using `ATTACH DATABASE` across CRM, ERP and Finance.
- Deterministic demo data and four knowledge documents.
- 16 unit tests covering policy, query, masking, MCP and audit tampering.
- CLI: `serve`, `stdio`, `seed-demo`, `verify-audit`, `call`, `version`.
- Dockerfile, docker-compose, CI, CodeQL, issue/PR templates.
- Documentation: owner decision memo, product, architecture, security, deployment, open-source operations, reference.

### Known limitations

- SQLite connectors are demo-grade.
- Static bearer tokens; no OIDC/SAML/SCIM or token exchange.
- Local hash chain, not WORM/SIEM.
- No HA, admin UI, connector marketplace or policy UI.
- 4 tools only; the 9-tool design is a roadmap.
- Private bridge does not mean zero data egress with a SaaS host.
