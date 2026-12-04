# Complete brain research citations

```text
brain/index.md                                   | 53 ++++++++++--------------
 brain/log.md                                     | 11 +++++
 brain/resources/api-problem-responses.md         | 41 ++++++++++++++++++
 brain/resources/atomic-rollback-tests.md         | 16 ++++++-
 brain/resources/dashboard-serving-and-state.md   | 41 ++++++++++++++++++
 brain/resources/immutable-reversal-behavior.md   | 26 +++++++++++-
 brain/resources/merchant-extension-boundaries.md | 43 +++++++++++++++++++
 brain/resources/para-evidence-conventions.md     | 10 ++---
 brain/resources/reconciliation.md                |  6 +--
 brain/resources/webhook-delivery-contract.md     | 40 ++++++++++++++++++
 docs/adr/0004-idempotency.md                     |  5 ++-
 docs/adr/0005-immutability.md                    | 17 +++-----
 docs/adr/0006-reversals.md                       | 14 +++----
 docs/adr/0007-provider-interface.md              | 10 ++---
 docs/adr/0008-error-model.md                     | 10 ++---
 docs/adr/0009-extensions.md                      |  7 ++--
 docs/adr/0010-webhook-outbox.md                  |  6 ++-
 docs/adr/0011-merchant-authorization.md          | 12 ++++--
 docs/adr/0013-dashboard-stack.md                 | 15 ++++---
 docs/testing.md                                  |  3 +-
 docs/testing/final-requirement-coverage.md       |  4 +-
 docs/testing/stage-1-skill-evaluation.md         | 10 +++++
 docs/testing/stage-4-results.md                  | 12 +++---
 docs/traceability.md                             |  6 +--
 24 files changed, 318 insertions(+), 100 deletions(-)
```

## 1. What changed

Revised Kanav's two research notes and Dayal's two research notes. Added four source notes, completed the ADR links and updated the source review and traceability records.

## 2. Why

SE-3, SE-5 and SB-3 require sources that support each decision and a way to find them from the ADR. The owners and reports keep the team's existing credit.

## 3. How it works

Follow the Brain index to the assigned research or supplemental sources. The revised ADRs point to specific decisions, code and test evidence.

## 4. How it was verified

Both strict validators, the documentation renderer, the 33-ID traceability check and the check for a research link in every ADR passed.

## 5. Risks, edge cases, and what could break

The team reported in-person source sign-off on the existing notes. GitHub review covers the exact revised files. The ingest log, live demos and release each need their own records.

## 6. Rollback / how to revert safely

Use a reviewed documentation revert to restore the previous links. This commit changes no ledger behavior or data.

## 7. Traceability row

See [Brain index](../../brain/index.md), [ADR evidence issue #34](https://github.com/Jdsb06/SELab_project/issues/34), [traceability](../traceability.md) and [Stage 4 follow-up](../testing/stage-4-results.md#submission-follow-up--5-december-2026).

## 8. Suggested owner and Conventional Commit message

Research owners: Kanav Kumar and Dayal Gupta. Suggested PR reviewers: the research owners and a teammate. Commit: `docs: complete Brain research citations and review records`.
