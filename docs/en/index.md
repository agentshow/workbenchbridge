---
title: "English"
has_children: true
nav_order: 90
permalink: /en/
---

# WorkbenchBridge — English docs

**An enterprise context contract layer with a lightweight runtime, extending to a governed interoperability control plane for multiple AI workbenches, business units and partner agents.**

Workbenches are easy to demo and hard to deploy. WorkbenchBridge sits between the workbench, other AI agent systems and the enterprise systems: one governed MCP endpoint, one enterprise-owned semantic contract, one policy and audit boundary, and many source connectors. By default it does not persist business rows in a new database, and it does not replace the workbench. Cross-source joins are processed transiently in the bridge under row, memory, timeout and audit limits. It is designed for multiple hosts, group business units and time-bound partner access; those broader capabilities are roadmap items, not 0.1 features. It is a poor fit for a single small workbench with two or three sources and no governance pressure.

## Start here

- [Quick start](quickstart.md) — run the MVP and call a tool in five minutes.
- [Architecture](architecture.md) — the data flow, the semantic contract and the MCP topology.
- [Security and private deployment](security.md) — what the bridge does and does not protect.
- [Contributing](contributing.md) — the low-friction path for code, connectors and docs.
- [License and trademark](licensing.md) — Apache-2.0 core and brand rules.

## What it is / is not

| It is | It is not |
| --- | --- |
| An enterprise context contract layer + lightweight runtime | A database, data warehouse or "single enterprise database" |
| A vendor-neutral MCP server that any compatible host can call | Another AI workbench, chat UI or agent platform |
| A policy enforcement point and audit boundary in front of source systems | A replacement for the workbench's own login, workspace permissions or UI |
| A semantic manifest owned by the enterprise | A hard-coded pile of vendor-specific prompts |
| A connector hub that can federate across sources | A data replication or ETL platform |

## Status

0.1 MVP: four MCP tools, a SQLite federation demo, server-side policy, hash-chain audit, HTTP and stdio transports, a non-data-bearing snapshot export, and 24 test definitions (23 run locally; the Docker Compose smoke check runs in CI). It uses demo bearer tokens and demo connectors; do not use it with real business data until the identity and source-authorization checks in the [production checklist](../04-deployment/production-checklist.md) are complete.

## Chinese docs

The deep operational docs are currently Chinese-first and are being translated over time. Start at the [Chinese docs home](../index.md). Translations are welcome.
