---
title: "Context Snapshot"
parent: "07 参考"
nav_order: 4
---

# Context Snapshot

`workbenchbridge snapshot` exports a **portable, non-data-bearing description** of the deployed bridge. It is designed for hand-off, review and change management, not for data movement.

## What it contains

| Section | Content | Why it matters |
| --- | --- | --- |
| `product` | Name and version | Identifies the producer |
| `manifest` | Metrics, definitions, owners, units, sensitivity and entity metadata | Lets another team or Agent understand the semantic contract |
| `policy` | Role clearance, region scope, row limits, masks and deny lists | Makes the governance posture inspectable |
| `sources` | Logical connector names and types only | Shows what the bridge is wired to without leaking paths or credentials |
| `audit` | Chain validity, checked event count and last hash | Provides an anchor for later verification |
| `boundaries` | Explicit flags for rows, credentials and paths | Prevents the file from being mistaken for a data export |

## What it deliberately excludes

- Business rows and row-level values.
- User tokens, bearer credentials, cookies or secrets.
- Connector filesystem paths, SQL statements or connection strings.
- Workbench prompts, chat transcripts or Agent memory.

## Command

```bash
python -m workbenchbridge --config config/config.json snapshot \
  --output context-snapshot.json
```

Without `--output`, JSON is printed to stdout.

## Intended use

1. A group HQ reviews a business unit's semantic contract before approving a peering link.
2. A partner onboarding team checks the policy surface before issuing a time-bound grant. See the [partner onboarding checklist](../06-operations/partner-onboarding-checklist.md).
3. An AI host or an external Agent asks for the contract it is about to rely on.
4. A change review compares two snapshots and sees which metric or role changed.
5. An audit team keeps the hash anchor alongside the audit log export.

See the [Context Snapshot review guide](../06-operations/context-snapshot-review.md) for the operational checklist covering forbidden content, policy review, audit anchors and review records.

## Boundaries

- A snapshot is **not** a backup. It does not contain source data.
- A snapshot is **not** an access grant. Possession of the file does not grant a token.
- A snapshot is **not** a signed attestation. Hashing/signing is a roadmap item; today it carries the audit chain anchor only.
- The file may still reveal business-sensitive **metadata** (metric names, owners, role structure). Treat it as internal unless reviewed.
