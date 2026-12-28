# WorkbenchBridge · 智台桥

**An enterprise context contract layer with a lightweight runtime, extending to a governed interoperability control plane.**

让多个 AI 工作台、事业部与伙伴 Agent，在受治理边界内协作。

**Start here:** [5-minute quickstart](docs/en/quickstart.md) · [Technical report (PDF)](paper/workbenchbridge-technical-report.pdf) · [Troubleshooting](docs/en/troubleshooting.md) · [Architecture](docs/02-architecture/architecture-overview.md) · [Product definition](docs/01-product/product-definition.md) · [Context interoperability](docs/01-product/interoperable-context.md) · [Contributor roadmap](docs/05-open-source/contributor-roadmap.md) · [Good first issues](https://github.com/agentshow/workbenchbridge/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) · [Discussions](https://github.com/agentshow/workbenchbridge/discussions)

![WorkbenchBridge](docs/assets/social-preview.png)

[![CI](https://github.com/agentshow/workbenchbridge/actions/workflows/ci.yml/badge.svg)](https://github.com/agentshow/workbenchbridge/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](pyproject.toml)
[![MCP](https://img.shields.io/badge/MCP-2025--06--18-6f42c1.svg)](docs/07-reference/mcp-tools.md)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25041419.svg)](https://doi.org/10.5281/zenodo.25041419)
[![Glama MCP server](https://glama.ai/mcp/servers/agentshow/workbenchbridge/badges/score.svg)](https://glama.ai/mcp/servers/agentshow/workbenchbridge)

> AI workbenches are easy to demo in a boardroom and hard to deploy across a real enterprise. WorkbenchBridge is the layer between them: one governed MCP endpoint, one enterprise-owned semantic contract, one policy and audit boundary, many source connectors, and clear boundaries for multiple workbenches, business units and external partners.

**Who it is for**

- Enterprise AI platform teams deploying workbenches into regulated environments.
- AI workbench vendors that need a reusable enterprise deployment layer.
- Architects and security teams that want one governed MCP boundary instead of N direct integrations.
- Groups with multiple business units, each running its own AI platform or workbench, that need shared semantics without centralising raw data.
- Enterprises that need to let a supplier, distributor or partner agent read a narrow, time-bound slice of their systems.

It is a poor fit for a single small workbench with two or three sources and no governance pressure; direct integrations are usually cheaper there. The value grows with the number of hosts, business units, compliance constraints and integration churn.

**Status: 0.1 MVP.** The bridge is runnable and tested, but it is not yet a production-certified product. It uses demo bearer tokens and SQLite demo connectors; do not point it at real business data until the identity and source-authorization checks in the [Production checklist](docs/04-deployment/production-checklist.md) are complete.

**In one line:** Enterprise context contract layer + lightweight runtime. Not a database, data warehouse, AI workbench, or ETL/replication platform.

**Run it:** [5-minute quickstart](docs/en/quickstart.md) (Python 3.11+) · [Docker demo](docs/04-deployment/docker.md): `docker compose up --build` · health check: `curl http://127.0.0.1:8787/health`

**Verify it:** [one-command smoke test](docs/en/quickstart.md#quickstart-smoke-test) — checks version, demo seed, `/health`, one permitted query, one denied query and the audit chain; the last line should be `All quickstart checks passed`.

---

## The problem in one picture

Without a bridge, every workbench integrates directly with every source system. The integration matrix grows with hosts × sources, and each host keeps its own copy of definitions, permissions and logs.

```mermaid
flowchart LR
    H1[AI workbench A] --> S1[CRM]
    H1 --> S2[ERP]
    H1 --> S3[Finance]
    H1 --> S4[Documents]
    H2[AI workbench B] --> S1
    H2 --> S2
    H2 --> S3
    H2 --> S4
```

With WorkbenchBridge, hosts connect to one governed endpoint. Source systems stay where they are. Definitions, permission rules and audit live with the enterprise, not inside each host.

```mermaid
flowchart LR
    U1[Employee in business unit A] --> H1[AI workbench A]
    U2[Employee in business unit B] --> H2[AI workbench B]
    H1 -->|MCP + user identity| B[WorkbenchBridge]
    H2 -->|MCP + user identity| B
    B --> M[Enterprise semantic manifest]
    B --> P[Policy + audit]
    B --> C[Connectors]
    C --> S1[CRM]
    C --> S2[ERP]
    C --> S3[Finance]
    C --> S4[Documents]
```

By default, the bridge does **not persist business rows** in a new database. It translates intent, applies permissions, performs bounded in-process joins where needed, assembles a cited context package, and records the access.

---

## What it is / what it is not

| It is | It is not |
| --- | --- |
| An enterprise context contract layer + lightweight runtime | A database, a data warehouse, or a "single enterprise database" |
| A vendor-neutral MCP server that any compatible host can call | Another AI workbench, chat UI, or agent platform |
| A policy enforcement point and audit boundary in front of source systems | A replacement for the workbench's own login, workspace permissions or UI |
| A semantic manifest owned by the enterprise | A hard-coded pile of vendor-specific prompts |
| A connector hub that can federate across sources | A data replication or ETL platform |

### Multi-workbench, multi-BU and partner boundaries

The design is deliberately not tied to one host or one company org chart.

| Pattern | What WorkbenchBridge provides | What it deliberately does not do |
| --- | --- | --- |
| One enterprise, 2–4 workbenches | One MCP endpoint, one semantic contract, one policy/audit boundary; an organization can replace a host without re-integrating sources, while each employee keeps one seat account | Become a chat UI, session store or agent runtime |
| Group with multiple business units | A lightweight control plane for shared semantics and audit; local execution at each BU edge; governed peering for cross-BU questions | Centralise raw data into a group data lake |
| External supplier / partner agent | A separate partner tenant, purpose-bound and time-bound grants, a narrow read-only tool surface, independent audit | Give partners the same token or tool surface as employees |
| M&A / reorganisation | Two edges plus a temporary semantic mapping; revoke the peering when the transition ends | Force an immediate system consolidation |

> A workbench connection is not a trust boundary. Neither is a business-unit boundary or a partner relationship. Every call still carries an identity, a tenant, a purpose and a policy decision.

---

## What the MVP includes

- **One MCP endpoint** at `POST /mcp` (JSON-RPC 2.0) and a **stdio transport** for desktop hosts.
- **Four intent tools**: `search_context`, `describe_metric`, `query_metric`, `get_entity_profile`.
- **Enterprise semantic manifest**: metric definitions, formulas, owners, periods, dimensions, source mappings, entity definitions.
- **Server-side policy**: role clearance, region scope, field masking, row limits, explicit deny lists.
- **Tamper-evident audit**: append-only SQLite hash chain, with `verify-audit`.
- **Context Snapshot preview**: `snapshot` exports the semantic contract, policy roles, logical sources and audit anchor as portable JSON — no business rows, tokens or connector paths.
- **Cross-source query**: one SQLite federation connection with `ATTACH DATABASE`, demonstrating a governed join across CRM, ERP and Finance.
- **Zero third-party runtime dependencies**: Python 3.11+ standard library only.
- **Demo data and 34 test definitions** (33 run locally; the Docker Compose smoke check runs in CI) covering manifest validation, permission boundaries, masking, cross-source joins, MCP calls, audit tampering, snapshot leakage checks and host smoke paths.

The MVP is deliberately small. It proves the mechanism, not the whole product. Multi-host, federation and partner-boundary work is on the roadmap, not in 0.1.

---

## Quick start

Requirements: Python 3.11+.

```bash
git clone https://github.com/agentshow/workbenchbridge.git
cd workbenchbridge
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
python -m workbenchbridge seed-demo
python -m workbenchbridge --config config/config.json serve
```

The server starts at `http://127.0.0.1:8787`. Health check:

```bash
curl http://127.0.0.1:8787/health
```

Call a tool from the command line:

```bash
python -m workbenchbridge --config config/config.json call \
  --tool query_metric \
  --user demo-finance-token \
  --args '{"metric_name":"net_revenue","filters":{"period":"2026Q4"}}'
```

Expected result: `east=315000`, `south=128000`, `north=190000`, unit `CNY`, with definition, sources and confidence.

Or verify the whole path in one command:

```bash
# macOS/Linux
bash scripts/quickstart-smoke.sh

# Windows PowerShell
powershell -ExecutionPolicy Bypass -File scripts\quickstart-smoke.ps1
```

The script starts its own server, runs the checks above, and stops what it started. Exit code `0` and `All quickstart checks passed` mean the demo path is healthy.

Export a non-data-bearing context snapshot for review or hand-off:

```bash
python -m workbenchbridge --config config/config.json snapshot \
  --output context-snapshot.json
```

The snapshot contains the semantic contract, policy roles, logical source names/types and audit anchor. It is not a data export and contains no rows, user tokens or connector paths.

### Demo identities

| Token | Role | What it can see |
| --- | --- | --- |
| `demo-sales-token` | Sales | East region only; PII masked; internal docs only |
| `demo-finance-token` | Finance | All regions; unmasked; confidential docs |
| `demo-intern-token` | Intern | East region only; no `net_revenue`; no customer profiles |

These tokens are demo fixtures. Never use them in production.

---

## Connect an AI workbench

Any host that supports MCP over HTTP can connect to:

```text
URL:   http://127.0.0.1:8787/mcp
Auth:  Authorization: Bearer <user-token>
Name:  workbenchbridge
```

For a desktop host that launches MCP servers over stdio:

```json
{
  "mcpServers": {
    "workbenchbridge": {
      "command": "python",
      "args": ["-m", "workbenchbridge", "--config", "config/config.json", "stdio"],
      "env": {
        "WORKBENCHBRIDGE_TOKEN": "demo-finance-token",
        "PYTHONPATH": "src"
      }
    }
  }
}
```

Host-specific notes and a generic `mcp.json` are in [examples/hosts](examples/hosts/README.md).

> A workbench connection is not a trust boundary. The bridge still authenticates the user and enforces policy on every call.

---

## The four tools

| Tool | Purpose | Key guardrail |
| --- | --- | --- |
| `search_context` | Search enterprise knowledge and return cited snippets | Document-level clearance and region filtering |
| `describe_metric` | Explain a governed metric: formula, owner, version, sources, periods | Metric-level deny list |
| `query_metric` | Query a metric with permission-aware filtering | The model never writes SQL; SQL comes from the manifest; region filter and row limit are injected |
| `get_entity_profile` | Get a masked entity profile plus related records | Entity clearance, region scope, field masking, related-record limits |

Full schemas and error codes: [MCP tools reference](docs/07-reference/mcp-tools.md).

---

## Core design rules

1. **Data stays in the source system.** The bridge stores definitions, policies and audit, not business rows.
2. **The enterprise owns the meaning.** Metrics and joins live in a versioned manifest with an owner, not in a vendor prompt.
3. **The model never writes SQL.** It asks for an intent; the bridge renders a reviewed query from the manifest.
4. **Deny by default.** Authentication, clearance, region, field mask and row limit are enforced server-side.
5. **Every access is explainable.** A response carries definition, sources, period, confidence and an audit event.
6. **Vendor neutrality is structural.** No host-specific branch in the core protocol path; hosts are replaceable.
7. **Private deployment is a spectrum, not a slogan.** The bridge keeps policy, logs and keys in the enterprise and minimizes what leaves; it does not claim "zero data egress" when a SaaS host still receives the context package.

---

## Why "WorkbenchBridge"?

- **Workbench**: the product exists to make AI workbenches deployable, not to become one.
- **Bridge**: it connects two sides that should not be hard-wired: the workbench and the enterprise's systems, meanings and controls.

Chinese name: **智台桥** — 智（AI/智能）+ 台（工作台）+ 桥（连接与转换）。

For a workbench vendor, the bridge is a reusable deployment layer: FDE effort moves from re-inventing connectors, definitions and audit per customer to configuring one governed contract. For the enterprise, it is a control layer: semantics, policy and audit stay with the enterprise, and a host or source app can be replaced without rebuilding the other side.

The old working name `ContextBridge` is kept only as a historical/technical codename in older research documents.

---

## Documentation

Start here:

- [English docs](docs/en/index.md) — core English pages for global users.
- [Technical report (PDF)](paper/workbenchbridge-technical-report.pdf) — 20-page English report; not peer reviewed. DOI: [10.5281/zenodo.25041419](https://doi.org/10.5281/zenodo.25041419).
- [One-page paper proposal](paper/proposal.pdf) — problem, contribution, evaluation, publication path.
- [为什么是 WorkbenchBridge](docs/00-overview/why-workbenchbridge.md) — the one-page narrative (Chinese).
- [Architecture overview](docs/02-architecture/architecture-overview.md)
- [Data flow and MCP topology](docs/02-architecture/data-flow-and-mcp-topology.md)
- [Semantic contract spec](docs/02-architecture/semantic-contract.md)
- [Policy and audit model](docs/02-architecture/policy-and-audit.md)
- [Security and threat model](docs/03-security/threat-model.md)
- [Private deployment and data boundary](docs/03-security/private-deployment.md)
- [Quick start](docs/en/quickstart.md) / [中文快速开始](docs/04-deployment/quickstart.md)
- [Troubleshooting](docs/en/troubleshooting.md)
- [Production checklist](docs/04-deployment/production-checklist.md)
- [Open-source governance](docs/05-open-source/governance.md)
- [License and trademark](LICENSING.md)
- [Support](SUPPORT.md)
- [Roadmap](ROADMAP.md)

---

## License and trademark

The code is **Apache-2.0**. You can run it, fork it, embed it in an internal platform, or build a connector for it. The project does not require a CLA; contributions use DCO sign-off.

The trademark **WorkbenchBridge / 智台桥** is separate from the code license. Forks may exist; they may not present themselves as the official project. This repository does not publish prices, customer terms or commercial commitments.

Read [LICENSING.md](LICENSING.md) for the license boundary and [TRADEMARK.md](TRADEMARK.md) for brand rules.

---

## Contributing

- Read [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
- Use DCO sign-off (`git commit -s`); the core does not require a CLA.
- Security issues: please do **not** open a public issue. See [SECURITY.md](SECURITY.md).
- Good first issues are labeled `good first issue`.
- Connector proposals use the connector request template.

---

## Limitations (read before production)

- SQLite connectors are demo-grade; production connectors need read-only credentials, pooling, timeouts, rate limits and source-specific query pushdown.
- Demo bearer tokens are not an identity provider; production needs OIDC/SAML, token exchange and per-user source credentials.
- Audit is a local hash chain, not WORM storage or an external SIEM integration.
- No HA, horizontal scaling, policy UI, admin console or connector marketplace yet.
- No verified host compatibility matrix yet. “Any MCP host” means protocol-level compatibility, not tested support for remote MCP, admin-managed deployment, per-user identity propagation or `resources`/`prompts`.
- The 4-tool surface is intentionally narrow; the 9-tool design in the older research report is a roadmap, not the current API.
- Context Snapshot is a review artifact, not a data export, access grant or signed proof.
- Private bridge does not mean zero data egress: a SaaS workbench still receives the assembled context package. See [Private deployment](docs/03-security/private-deployment.md).

---

## Community

- Ask architecture and deployment questions in [Discussions](https://github.com/agentshow/workbenchbridge/discussions).
- Pick up a scoped task from [good first issues](https://github.com/agentshow/workbenchbridge/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).
- Follow changes in [Releases](https://github.com/agentshow/workbenchbridge/releases) and the [CHANGELOG](CHANGELOG.md).
- Maintainer and response targets: [MAINTAINERS.md](MAINTAINERS.md).

---

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
