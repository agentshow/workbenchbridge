# Zenodo deposit guide: WorkbenchBridge Technical Report

This guide covers the **Zenodo-only** archival route for the WorkbenchBridge
technical report (`WB-TR-2026-01`, version 0.1.2). arXiv is intentionally not
pursued. Zenodo provides a DOI and a citable record; it does not provide peer
review.

**Published record:** [10.5281/zenodo.25041419](https://doi.org/10.5281/zenodo.25041419) (version 0.1.2, 2026-12-10).

## Why Zenodo only

Zenodo accepts research outputs such as publications, reports, preprints, data,
software, and presentations. It assigns a DOI when a record is published. The
DOI is a persistent identifier, not a peer-review stamp. This is the right
fit for a technical report that should be public, versioned, and citable while
the project seeks pilot data and a later peer-reviewed venue.

## Metadata

**Title**

WorkbenchBridge: A Governed Context Contract Layer for Enterprise AI Workbenches

**Creator**

Yue, Forrest (WorkbenchBridge Project)

**Report identifier**

WB-TR-2026-01

**Version**

0.1.2

**Publication date**

2026-12-10

**Language**

English

**Resource type**

`Publication` -> `Report` (the deposited v0.1.2 record uses `Report`).

**License (confirmed by author)**

CC BY 4.0 for the report text. The repository code remains Apache-2.0.

**Keywords**

enterprise AI; Model Context Protocol; context contract; semantic layer;
data governance; auditability; private deployment

**Description / abstract**

Enterprises increasingly run several AI workbenches, assistants, and partner
agents against the same business context. Each host tends to build its own
connectors, metric definitions, permission checks, and audit trail, producing
an H x S integration problem between hosts and sources. The Model Context
Protocol (MCP) standardizes how a host discovers and calls tools, but it does
not define an enterprise-owned semantic contract, a data-access policy, or an
auditable evidence chain. This report presents WorkbenchBridge, an open-source
0.1 prototype that treats a versioned, enterprise-owned context contract as the
unit of interoperability. The contract covers business semantics, entity
definitions, source bindings, role/region/clearance policy, audit expectations,
and lifecycle ownership. A lightweight runtime exposes four governed MCP tools,
renders SQL only from an approved manifest, enforces data-access policy at the
point of query, and appends every call to a SHA-256 hash chain. It exports a
portable context snapshot that contains contract metadata but no business rows,
tokens, or connector paths.

We evaluate the mechanism rather than production readiness. The 20-test suite
passes in full; a cross-source metric returns the expected regional values;
role, region, field-mask, deny-list, and confidential-document scenarios behave
as specified. On a deterministic four-source demo, in-process tool p95 latency
ranges from 3.6 to 4.4 ms, localhost HTTP MCP p95 is 6.0 ms, audit verification
of 880 events takes 12.8 ms, and the snapshot is 2,967 bytes with no row, token,
path, or SQL leakage detected by the tests. These numbers are mechanism-level
and deliberately bounded: the prototype uses demo bearer tokens, SQLite
federation, a single process, and no real enterprise pilots. The report
articulates the design invariants, the evidence the prototype actually
provides, and the work required before a peer-reviewed industry experience
paper or a production deployment can be justified.

**Related identifiers**

- GitHub repository: https://github.com/agentshow/workbenchbridge
- GitHub report folder: https://github.com/agentshow/workbenchbridge/tree/main/paper
- GitHub release: https://github.com/agentshow/workbenchbridge/releases/tag/paper-v0.1.2

## Account setup

Official page: [Create an account](https://help.zenodo.org/docs/get-started/create-an-account/).

Recommended identity design:

- Sign up with **GitHub** (`agentshow`) so the account is linked to the
  repository and future software releases.
- Display name: `Forrest Yue`.
- Affiliation: `WorkbenchBridge Project` (confirmed by author).
- Email: `forrestyue@126.com` (GitHub primary email; confirmed by author).
- ORCID: optional but useful for author disambiguation; link it in the Zenodo
  profile if you have one.
- Enable two-factor authentication on GitHub or ORCID. Zenodo local accounts
  do not support 2FA.

If GitHub sign-up does not expose an email address, Zenodo will ask you to
provide one. Do not use an email you cannot access.

## Deposit steps

Official page: [Create new upload](https://help.zenodo.org/docs/deposit/create-new-upload/).

1. Sign in and click **New upload**.
2. Upload `paper/workbenchbridge-technical-report.pdf` and
   `paper/workbenchbridge-technical-report.tex` so the record is reproducible.
3. Fill the metadata above. Select `Publication` and `Report`.
4. Optional: click **Reserve DOI** before publishing if you want to print the
   DOI in the PDF. If you reserve it, recompile the PDF with the DOI, then
   upload the updated file before publishing. If you skip this step, Zenodo
   assigns the DOI when you publish.
5. Review the preview, choose the license, and click **Publish**. A published
   record is persistent: files cannot be removed or replaced after publication,
   although metadata can be edited and a new version can be uploaded later.
6. Copy the DOI and record URL. Send them to Alisa so the repository citation
   files can be updated.

## Optional GitHub integration

Zenodo can archive GitHub releases and assign a DOI to each release. This is
useful for the software, but it is not required for the report. If you enable
it, connect GitHub in the Zenodo profile, turn on the repository, and create a
GitHub release. The report itself should still be uploaded directly as a
`Publication` record so its DOI describes the document, not the repository
snapshot.

Official page: [Linking accounts](https://help.zenodo.org/docs/profile/linking-accounts/).

## What Alisa can and cannot do

**Can do after you sign in and authorize the browser session:**

- Fill the deposit form, upload the PDF and LaTeX source, and reserve a DOI.
- Check the preview and metadata against this guide.
- Update `CITATION.cff`, `paper/README.md`, the root README, and GitHub release
  notes with the DOI.
- Monitor the record and prepare a new version when the report changes.

**Cannot do for you:**

- Create the account in your name, accept the terms of service, or verify your
  email.
- Handle your password or two-factor authentication.
- Choose your legal name, affiliation, or license without your confirmation.
- Publish without explicit author confirmation. The v0.1.2 Publish action was
  explicitly authorized by the author in the deposit session.

## Deposit status (published)

- Record: [10.5281/zenodo.25041419](https://doi.org/10.5281/zenodo.25041419)
- Concept DOI (all versions): [10.5281/zenodo.25041418](https://doi.org/10.5281/zenodo.25041418)
- Account email: `forrestyue@126.com` (GitHub primary email; confirmed).
- Creator and affiliation: `Yue, Forrest` / `WorkbenchBridge Project` (confirmed).
- Report license: CC BY 4.0 (confirmed); code remains Apache-2.0.
- Resource type: `Publication` -> `Report`.
- Version: 0.1.2; 20 pages; English.
- Files: report PDF (261,946 bytes) and LaTeX source (61,432 bytes).
- Published: 2026-12-10.
- Remaining action: none for v0.1.2. Create a new version for later report changes.

## Post-publication checklist

- [x] Add `doi: 10.5281/zenodo.25041419` to `CITATION.cff`.
- [x] Replace the repository URL in the BibTeX entry with the DOI URL.
- [x] Add a DOI badge or link to `paper/README.md` and the root README.
- [x] Keep the GitHub `paper/` folder as the source of truth; use the Zenodo DOI
  for citation and archival priority.
- [ ] For a later peer-reviewed paper, write a new paper with pilot data; do not
  present the Zenodo DOI as a journal DOI or as peer review.
