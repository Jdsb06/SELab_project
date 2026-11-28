# Days one through six closeout

```text
.github/workflows/ci.yml          |  23 ++++++++
 README.md                         |  14 +++--
 docs/reports/days-1-6-closeout.md | 107 ++++++++++++++++++++++++++++++++++++++
 docs/traceability.md              |  22 ++++----
 docs/user-guide-dashboard.md      |   7 ++-
 frontend/package-lock.json        |   5 +-
 frontend/package.json             |   1 +
 frontend/src/pages.test.tsx       |   4 +-
 8 files changed, 161 insertions(+), 22 deletions(-)
```

## 1. What changed

Document the Days 1–6 closeout, review outcomes, dashboards and traceability. Add the hosted image scan and CycloneDX job. Align private dashboard package metadata with v1.0.0.

## 2. Why

The release requires attributable review and proof from the tested image. The prior handoffs left image scanning, SBOM generation and an issue-to-evidence reconciliation.

## 3. How it works

The Docker job downloads a checksum-pinned Trivy binary, scans its own local image and uploads CycloneDX evidence. The report maps each original PR to reviewed behavior, fixes and outstanding human gates.

## 4. How it was verified

The two local suites, browser matrix, strict validators and release dry run passed. The workflow steps passed shell syntax validation. Hosted Docker verification exercises image and scanner behavior together.

## 5. Risks, edge cases, and what could break

The vulnerability scan records findings for review. Release tags require the course walkthrough, reviewed merges and successful release evidence.

## 6. Rollback / how to revert safely

Revert the documentation and evidence job changes if replaced by equivalent release policy. No ledger state changes.

## 7. Traceability row

SE-5, TQ-7/TQ-8 and Stage 4 → [#29](https://github.com/Jdsb06/SELab_project/issues/29), [#59](https://github.com/Jdsb06/SELab_project/issues/59) → [report](../reports/days-1-6-closeout.md) → local-check → PENDING-HUMAN: Review records and release approval.

## 8. Suggested owner and Conventional Commit message

Suggested owner D. docs(release): record Days 1–6 closeout and image evidence.
