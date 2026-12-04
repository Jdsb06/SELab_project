---
title: Stage 4 review draft
type: stage-review
created: 2026-12-04
requirements: [FR-1, FR-2, FR-3, FR-4, FR-5, SK-1, SK-2, SK-5, SB-2, TQ-7, SE-5]
sources:
  - "docs/testing/stage-4-results.md"
  - "https://github.com/Jdsb06/SELab_project/issues/59#issuecomment-7417648199"
  - "https://github.com/Jdsb06/SELab_project/pull/102"
---

# Stage 4 review draft

The 3 and 4 December 2026 rehearsals were AI-assisted. The 4 December run used `105cec465606f8142507d1efbf78a809b756c742` with extensions and the dashboard disabled. The live session date, attendees, tested revision and team feedback still need to be recorded by Kanav.

## What worked in the rehearsal

- Two INR wallets started at zero. The CLI seeded 1,000 paise and rejected a second seed.
- A 200-paise transfer and its exact retry returned the same response. Changing the amount with the same key returned HTTP 409.
- With 800 paise available, one of two competing 600-paise debits posted. The other was rejected for insufficient funds.
- Reversing the original transfer left the original entries intact. A second reversal with a new key was rejected.
- Admin reconciliation found four transactions, 2,000 paise on each side and no balance differences.
- The transfer simulation passed, the local check passed all 388 tests and the query found [[resources/sqlite-concurrency]].

## What to cover live

Follow the concurrency note to ADR 0002, then show how the writer transaction protects the balance check and how the competing-transfer test verifies the outcome. [ADR 0002](../../docs/adr/0002-sqlite-wal.md) · [Writer transaction](../../app/providers/sqlite/__init__.py#L82) · [Competing-transfer test](../../tests/e2e/test_wallet_workflows.py#L107)

## What to record after the session

Add the actual date, attendees, SHA and the result of each live check. Record any unexpected failures and a change requested by the team, if applicable. The automated rehearsal passed with one upstream test-client deprecation warning.

[[log]] · [[projects/day-4-ai-session]] · [[resources/atomic-rollback-tests]] · [[resources/immutable-reversal-behavior]] · [Test report](../../docs/testing/stage-4-results.md)
