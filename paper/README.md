# WorkbenchBridge Technical Report

**Title:** WorkbenchBridge: A Governed Context Contract Layer for Enterprise AI Workbenches  
**Author:** Forrest Yue, WorkbenchBridge Project  
**Report ID:** WB-TR-2026-01  
**Version:** 0.1.2  
**Date:** December 2026  
**Status:** Preprint-style technical report. Not peer reviewed. Published on Zenodo: **DOI [10.5281/zenodo.25041419](https://doi.org/10.5281/zenodo.25041419)**. arXiv is not pursued.

## Files

| File | Purpose |
| --- | --- |
| `proposal.md` / `proposal.pdf` | One-page paper proposal: problem, questions, contribution, method, audience, publication path |
| `workbenchbridge-technical-report.tex` | LaTeX source for the 20-page technical report |
| `workbenchbridge-technical-report.pdf` | Compiled technical report |
| `figures/*.dot` / `figures/*.pdf` | Graphviz sources and compiled figures |
| `evaluation/benchmark.py` | Reproducible in-process and HTTP microbenchmarks |
| `evaluation/benchmark-results.json` | Raw results used in Section 7 |

## Abstract

WorkbenchBridge is an open-source 0.1 prototype of an enterprise-owned
**context contract layer** for AI workbenches. It treats semantics, entity
definitions, source bindings, data-access policy, audit expectations, and
lifecycle ownership as one reviewable contract. A lightweight MCP-native
runtime exposes four governed tools, renders SQL only from an approved
manifest, enforces role/region/clearance/field/row policy at the point of
query, and appends every call to a SHA-256 hash chain. It exports a portable
context snapshot with no business rows, credentials, connector paths, or SQL.

The report evaluates the mechanism, not production readiness: 20/20 tests,
governance scenarios, in-process and localhost HTTP latency, audit verification,
and snapshot leakage checks. The 0.1 prototype uses demo bearer tokens,
SQLite federation, and a single process. It does not yet include enterprise
identity, production connectors, multi-tenancy, partner isolation, WORM audit
storage, high availability, or real enterprise pilots.

## What this is and is not

This is a **technical report** intended to make the design reviewable and
citable before a peer-reviewed industry experience paper is attempted. It is
not a product data sheet, a peer-reviewed article, a security certification,
or a claim of production readiness. The report states its limitations
explicitly and does not claim zero data egress.

## Publication path

1. **Now:** GitHub repository (this folder) with PDF and LaTeX; Zenodo
   archival record with DOI [10.5281/zenodo.25041419](https://doi.org/10.5281/zenodo.25041419).
   arXiv is not pursued for this version.
2. **After 2-3 real pilots with quantitative data:** peer-reviewed industry
   experience paper for IEEE Software, IEEE EDOC industry track, or PVLDB
   Industrial Track, depending on whether the contribution is framed as
   software engineering, enterprise computing, or data federation.

## Reproduce

From the repository root:

```bash
python -m venv .venv
.venv/bin/pip install -e .
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m workbenchbridge --config config/config.json seed-demo
.venv/bin/python paper/evaluation/benchmark.py
```

Compile the report (requires a LaTeX installation with `pdflatex` and
Graphviz):

```bash
cd paper
for f in figures/*.dot; do dot -Tpdf "$f" -o "${f%.dot}.pdf"; done
pdflatex workbenchbridge-technical-report.tex
pdflatex workbenchbridge-technical-report.tex
```

The reference run used CPython 3.12.11 on Linux 6.6.95, two vCPUs, and local
SQLite demo databases. Latency numbers are mechanism-level indicators, not
capacity planning inputs.

## How to cite

Cite the Zenodo archival record:

```bibtex
@techreport{yue2026workbenchbridge,
  author      = {Forrest Yue},
  title       = {WorkbenchBridge: A Governed Context Contract Layer for Enterprise AI Workbenches},
  institution = {WorkbenchBridge Project},
  type        = {Technical Report},
  number      = {WB-TR-2026-01},
  year        = {2026},
  month       = {December},
  doi         = {10.5281/zenodo.25041419},
  url         = {https://doi.org/10.5281/zenodo.25041419}
}
```

The DOI identifies the archived version. It does not imply peer review.

## License

The repository source code is Apache-2.0. The report text is
Copyright 2026 Forrest Yue and licensed under CC BY 4.0. Do not assume a
text license from the code license.
