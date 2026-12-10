# Paper Proposal

**Title:** WorkbenchBridge: A Governed Context Contract Layer for Enterprise AI Workbenches

**Author:** Forrest Yue, WorkbenchBridge Project  
**Version:** 0.1.2  
**Date:** December 2026  
**Document type:** Technical report proposal (not peer reviewed)

## Problem

Enterprises deploy multiple AI workbenches, assistants, and partner agents against the same business context. Each host builds its own connectors, definitions, permission checks, and audit trail, producing an N x M integration problem. MCP standardizes tool discovery and invocation, but not an enterprise-owned semantic contract, data-access policy, or evidence chain. Semantic layers, data virtualizers, policy engines, and API gateways solve adjacent problems; none is a lightweight, MCP-native boundary shared by multiple workbenches.

## Research questions

1. Can a small, enterprise-owned context contract - semantics, entities, policy, source bindings, and audit expectations - become the unit of interoperability between AI workbenches and heterogeneous sources?
2. Can a lightweight runtime enforce that contract at the point of data access without copying business rows or letting the model write SQL?
3. What can a 0.1 prototype demonstrate about correctness, latency, auditability, and deployment simplicity, and what remains unproven without real pilots?

## Contribution

- **C1, contract abstraction.** A formal description of the context contract, its governance invariants, and its role as the unit of host/source interoperability.
- **C2, runtime.** An MCP-native implementation with four governed tools, HTTP and stdio transports, a manifest-driven query planner, policy enforcement, and a hash-chained audit log.
- **C3, evidence model.** A portable context snapshot with no business rows, credentials, connector paths, or SQL.
- **C4, evaluation.** A reproducible 20-test suite, policy scenarios, microbenchmarks, audit-verification measurements, and a documented threat/limitations analysis.

## Method and evaluation

The work follows design-science methodology: build an artifact, demonstrate it on a deterministic four-source demo, and evaluate it against explicit requirements. The evaluation is mechanism-level, not a production benchmark or a user study. It measures: (a) correctness across 20 automated tests; (b) tool and HTTP latency; (c) audit verification and tamper detection; (d) regional, clearance, field-mask, and deny-list policy outcomes; and (e) snapshot leakage checks. The report states prototype limits explicitly and does not claim zero data egress or production readiness.

## Audience

Enterprise AI platform architects, MCP implementers, CIO/security and compliance teams, AI workbench vendors, and applied systems researchers working on enterprise interoperability and governed context.

## Publication path

- **Now:** technical report and PDF in the GitHub repository, with a citable record on Zenodo (DOI [10.5281/zenodo.25041419](https://doi.org/10.5281/zenodo.25041419)). arXiv is not pursued.
- **After 2-3 pilots with quantitative data:** a peer-reviewed industry experience paper for IEEE Software, IEEE EDOC industry track, or PVLDB Industrial Track, depending on whether the contribution is framed as software engineering, enterprise computing, or data federation.
