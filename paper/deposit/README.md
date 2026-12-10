# Deposit and account guide: arXiv + Zenodo

This guide is for the WorkbenchBridge technical report (`WB-TR-2026-01`,
version 0.1.1). It is not a legal or submission guarantee. Platform policies
change; check the linked official pages before you submit.

## Recommended sequence

1. **GitHub:** publish the report folder and PDF (already done).
2. **Zenodo:** create an account, upload the PDF as a `Publication` record,
   and get a DOI. Zenodo is the low-friction archival layer and has no
   academic endorsement requirement.
3. **arXiv:** create an account and attempt a `cs.SE` submission. arXiv is
   moderated, not peer reviewed, and first-time authors may need an
   endorsement. If endorsement is not available, Zenodo plus GitHub is still
   a citable public record; revisit arXiv when an endorser is available.

Do not describe either platform as peer review.

## Copy-paste metadata

**Title**

WorkbenchBridge: A Governed Context Contract Layer for Enterprise AI Workbenches

**Author / creator**

Forrest Yue (WorkbenchBridge Project)

**Report identifier**

WB-TR-2026-01

**Version**

0.1.1

**Publication date**

2026-12-10

**Language**

English

**Resource type**

- Zenodo: `Publication` -> `Preprint` (use `Report` if the form offers it).
- arXiv: primary category `cs.SE` (software engineering). A `cs.AI`
  cross-list is optional and should be added only if the submission allows it.

**Abstract**

Enterprises increasingly run several AI workbenches, assistants, and partner agents against the same business context. Each host tends to build its own connectors, metric definitions, permission checks, and audit trail, producing an H x S integration problem between hosts and sources. The Model Context Protocol (MCP) standardizes how a host discovers and calls tools, but it does not define an enterprise-owned semantic contract, a data-access policy, or an auditable evidence chain. This report presents WorkbenchBridge, an open-source 0.1 prototype that treats a versioned, enterprise-owned context contract as the unit of interoperability. The contract covers business semantics, entity definitions, source bindings, role/region/clearance policy, audit expectations, and lifecycle ownership. A lightweight runtime exposes four governed MCP tools, renders SQL only from an approved manifest, enforces data-access policy at the point of query, and appends every call to a SHA-256 hash chain. It exports a portable context snapshot that contains contract metadata but no business rows, tokens, or connector paths.

We evaluate the mechanism rather than production readiness. The 20-test suite passes in full; a cross-source metric returns the expected regional values; role, region, field-mask, deny-list, and confidential-document scenarios behave as specified. On a deterministic four-source demo, in-process tool p95 latency ranges from 3.6 to 4.4 ms, localhost HTTP MCP p95 is 6.0 ms, audit verification of 880 events takes 12.8 ms, and the snapshot is 2,967 bytes with no row, token, path, or SQL leakage detected by the tests. These numbers are mechanism-level and deliberately bounded: the prototype uses demo bearer tokens, SQLite federation, a single process, and no real enterprise pilots. The report articulates the design invariants, the evidence the prototype actually provides, and the work required before a peer-reviewed industry experience paper or a production deployment can be justified.

**Keywords**

enterprise AI; Model Context Protocol; context contract; semantic layer;
data governance; auditability; private deployment

**Comments / notes**

20 pages, 4 figures, 8 tables. Technical report v0.1.1. Code and demo data:
https://github.com/agentshow/workbenchbridge. Not peer reviewed.

**License (recommended, confirm before submitting)**

CC BY 4.0 for the report text. The repository code remains Apache-2.0. If you
prefer a different license, choose it before the first deposit; changing a
license after publication is harder and may not be possible on arXiv.

**Related identifiers**

- GitHub repository: https://github.com/agentshow/workbenchbridge
- GitHub report folder: https://github.com/agentshow/workbenchbridge/tree/main/paper
- After arXiv/Zenodo: add the arXiv ID and DOI to each other's metadata.

## Zenodo setup

Official pages: [create an account](https://help.zenodo.org/docs/get-started/create-an-account/),
[create a new upload](https://help.zenodo.org/docs/deposit/create-new-upload/),
[GitHub integration](https://help.zenodo.org/docs/profile/linking-accounts/).

1. Go to `https://zenodo.org` and choose **Sign up**. GitHub sign-up is
   recommended because it also enables repository archiving later. ORCID or a
   local account also works.
2. Verify the email address. You cannot make your first upload until the
   email is confirmed.
3. In the profile menu, connect GitHub if you want automatic archiving of
   GitHub releases. Authorize the Zenodo application.
4. Click **New upload**; upload
   `paper/workbenchbridge-technical-report.pdf` (and optionally the LaTeX
   source and figures as a ZIP).
5. Fill the metadata above. Use **Reserve DOI** if you want the DOI printed in
   the PDF before publication; otherwise the DOI is assigned when you publish.
6. Choose the license and visibility. Publish only after reviewing the
   preview. A published Zenodo record is persistent; files cannot be removed
   after publication, though metadata can be edited and new versions can be
   uploaded.

**What you get:** a DataCite DOI and a citable record. It is not a peer-review
stamp.

## arXiv setup

Official pages: [author registration](https://info.arxiv.org/help/registerhelp.html),
[submission guidelines](https://info.arxiv.org/help/submit/),
[endorsement](https://info.arxiv.org/help/endorsement.html),
[moderation](https://info.arxiv.org/help/moderation/index.html).

1. Register at `https://arxiv.org/user/register`. You need a unique username,
   a password, your name, an organization affiliation, and an email address.
   If you are unaffiliated, the registration guidance allows `Independent`.
   Do not misrepresent an affiliation.
2. Verify the email. arXiv permits only one registered account per person.
3. Start a new submission and choose `cs.SE`. If arXiv requires endorsement,
   it will email you an endorsement request link and code. Send that link
   personally to an established arXiv author in computer science who knows
   your work; do not mass-email endorsers.
4. Upload the LaTeX source (preferred) or the PDF. The report's `.tex` uses
   standard TeX Live packages and PDF figures. Check the compiled PDF in the
   arXiv preview.
5. Fill the metadata, choose the license, and submit. arXiv moderation checks
   topicality and scholarly standards; it is not a peer review and can
   decline a submission.

**Endorsement note (2026 policy):** arXiv's updated policy requires new
submitters to have both an institutional email and prior authorship in the
relevant endorsement domain, or a personal endorsement from an established
arXiv author. This is the main practical blocker for a first-time independent
author. Zenodo does not have this requirement.

## What Alisa can and cannot do

**Can do after you log in / authorize:**

- Prepare the PDF, LaTeX source, figures, abstract, keywords, and metadata.
- Fill deposit forms in a browser session you have opened and authorized.
- Upload files, reserve a DOI, preview the record, and walk through the final
  confirmation.
- Update `CITATION.cff`, `paper/README.md`, the root README, and GitHub release
  notes with the assigned DOI/arXiv ID.
- Monitor the record and prepare a new version when the report changes.

**Cannot do for you:**

- Create an account in your name, accept terms of service, verify your email,
  or handle your password/2FA.
- Choose your legal name, affiliation, or license without your confirmation.
- Submit as a third party where the platform requires self-submission.
- Guarantee arXiv acceptance or an endorsement.

## Inputs needed from Forrest

1. The email to use for arXiv and Zenodo (do not send a password).
2. Affiliation choice: `Independent` is the safe default; use an institution
   only if it is your current, accurate affiliation.
3. License choice: CC BY 4.0 recommended for the report text; code remains
   Apache-2.0.
4. ORCID (optional, useful for author disambiguation).
5. If arXiv requires endorsement: the name/contact of a willing cs.SE
   endorser, or a decision to defer arXiv and use Zenodo first.

## After publication

- Add the DOI and arXiv ID to `CITATION.cff` and `paper/README.md`.
- Add a DOI badge or link to the root README.
- Create a GitHub release `paper-v0.1.1` with the PDF and proposal attached.
- Keep the GitHub `paper/` folder as the source of truth; use Zenodo/arXiv
  for archival citation.
- For a later peer-reviewed paper, do not reuse the technical report's
  preprint DOI as a journal DOI. Write a new paper with pilot data and submit
  to the selected venue.
