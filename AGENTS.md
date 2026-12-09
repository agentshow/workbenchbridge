# AGENTS.md

This file is for AI coding agents and human contributors who work on WorkbenchBridge. It is the project-level instruction file; if a tool supports `AGENTS.md`, it should read this before changing code or docs.

## Read first

1. [`README.md`](README.md) — current positioning, 0.1 scope and quickstart.
2. [`docs/01-product/product-definition.md`](docs/01-product/product-definition.md) — canonical product definition.
3. [`docs/05-open-source/contributor-roadmap.md`](docs/05-open-source/contributor-roadmap.md) — current priorities and scoped PR sequence.
4. [`GOVERNANCE.md`](GOVERNANCE.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md) — review tiers and owner-only decisions.
5. [`docs/02-architecture/architecture-overview.md`](docs/02-architecture/architecture-overview.md) — architecture boundaries.

## Current truth (do not overstate)

- 0.1 MVP is runnable, but not production-certified.
- 0.1 implements **4** MCP tools: `search_context`, `describe_metric`, `query_metric`, `get_entity_profile`.
- 0.1 supports MCP **tools** only; `resources` and `prompts` are not implemented yet.
- 0.1 uses SQLite demo data and a SQLite federation demo; it is not a multi-tenant or partner-ready product.
- 0.1 uses demo bearer tokens, not an IdP. Do not use it with real business data until per-user identity mapping and source authorization are implemented.
- Context Snapshot export is implemented as a non-data-bearing review artifact. It is not a data export, access grant or signed proof.
- Multi-host registry, partner tenants, BU peering and Context Packet are roadmap items. Describe them as planned unless the code and tests prove otherwise.
- Never claim full compatibility with Interoperable Context, AGENTS.md, Agent Skills or Agent Plugins.

## Development

```bash
python -m venv .venv
python -m pip install -e .
python -m workbenchbridge seed-demo
PYTHONPATH=src python -m unittest discover -s tests -v
```

- Python 3.11+; standard library first.
- Do not add a runtime dependency without an owner decision.
- Do not let a model write SQL. SQL must come from the semantic manifest.
- Permission checks must be server-side; never trust the client or the host.
- Do not log tokens, customer data, PII or secret values.

## PR rules

- One concern per PR; keep it reviewable.
- Behavior changes need tests; public behavior/config/schema changes need docs.
- Sign off commits with DCO: `git commit -s`.
- Do not edit `.github/workflows/*` unless you have the `workflow` scope and owner approval; the current automation token deliberately does not.
- Do not create fake contributors, fake reviews or fake community activity.
- For authentication, authorization, encryption, audit-chain integrity, data egress, new dependencies, CI secrets, licensing/trademarks, or breaking MCP/API changes: open an issue/RFC and wait for an owner decision.

## Where to contribute

- Fast lane: docs, translations, host examples, tests, error messages, Docker/CI fixes.
- Core review: MCP behavior, manifest, policy, audit, connectors.
- RFC first: partner boundary, BU federation, identity/token exchange, context snapshot format, new protocol surface.

See [`docs/05-open-source/contributor-roadmap.md`](docs/05-open-source/contributor-roadmap.md) for the current queue.
