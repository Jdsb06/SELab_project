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

This written review covers the 3 and 4 December 2026 rehearsals. The 4 December run used `105cec465606f8142507d1efbf78a809b756c742` with extensions and the dashboard disabled. The [session note](day-4-ai-session.md) records how the rehearsal and review were prepared.

## What worked in the rehearsal

- Two INR wallets started at zero. The CLI seeded 1,000 paise and rejected a second seed.
- A 200-paise transfer and its exact retry returned the same response. Changing the amount with the same key returned HTTP 409.
- With 800 paise available, one of two competing 600-paise debits posted. The other was rejected for insufficient funds.
- Reversing the original transfer left the original entries intact. A second reversal with a new key was rejected.
- Admin reconciliation found four transactions, 2,000 paise on each side and no balance differences.
- The transfer simulation passed, the local check passed all 388 tests and the query found [[resources/sqlite-concurrency]].

## What the checks show

The competing-debit result matches the design in [[resources/sqlite-concurrency]]. Each request checks the balance inside a write transaction. When the second request gets its turn, it sees the balance left by the first transfer and rejects the debit. [ADR 0002](../../docs/adr/0002-sqlite-wal.md) · [Writer transaction](../../app/providers/sqlite/__init__.py#L82) · [Competing-transfer test](../../tests/e2e/test_wallet_workflows.py#L107)

## What to improve

The automated rehearsal passed with one upstream test-client deprecation warning. For the next rehearsal, keep the tested commit and its CI links beside the result. That makes it clear which app version the checks cover after more changes land.

The written evidence is ready for review. Live acceptance remains open under [#59](https://github.com/Jdsb06/SELab_project/issues/59).

[[log]] · [[projects/day-4-ai-session]] · [[resources/atomic-rollback-tests]] · [[resources/immutable-reversal-behavior]] · [Test report](../../docs/testing/stage-4-results.md)
