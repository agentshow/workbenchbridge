---
title: "English"
has_children: true
nav_order: 90
permalink: /en/
---

# WorkbenchBridge — English docs

**A vendor-neutral interoperability control plane for multiple AI workbenches, business units and partner agents.**

Workbenches are easy to demo and hard to deploy. WorkbenchBridge sits between the workbench, other AI agent systems and the enterprise systems: one governed MCP endpoint, one enterprise-owned semantic contract, one policy and audit boundary, and many source connectors. By default it does not copy business data into a new database, and it does not replace the workbench. It is designed for multiple hosts, group business units and time-bound partner access; those latter capabilities are roadmap items, not 0.1 features.

## Start here

- [Quick start](quickstart.md) — run the MVP and call a tool in five minutes.
- [Architecture](architecture.md) — the data flow, the semantic contract and the MCP topology.
- [Security and private deployment](security.md) — what the bridge does and does not protect.
- [Contributing](contributing.md) — the low-friction path for code, connectors and docs.
- [Licensing and commercial boundary](licensing.md) — Apache-2.0 core, trademarks and separate commercial work.

## What it is / is not

| It is | It is not |
| --- | --- |
| An enterprise context contract layer + lightweight runtime | A database, data warehouse or "single enterprise database" |
| A vendor-neutral MCP server that any compatible host can call | Another AI workbench, chat UI or agent platform |
| A policy enforcement point and audit boundary in front of source systems | A replacement for the workbench's own login, workspace permissions or UI |
| A semantic manifest owned by the enterprise | A hard-coded pile of vendor-specific prompts |
| A connector hub that can federate across sources | A data replication or ETL platform |

## Status

0.1 MVP: four MCP tools, a SQLite federation demo, server-side policy, hash-chain audit, HTTP and stdio transports, a non-data-bearing snapshot export, and 20 tests. Read the [production checklist](../04-deployment/production-checklist.md) before using real data.

## Chinese docs

The deep operational docs are currently Chinese-first and are being translated over time. Start at the [Chinese docs home](../index.md). Translations are welcome.
