# Public transaction boundary

```text
app/application/ledger.py                   | 5 +++--
 docs/reports/days-1-6-closeout.md           | 2 +-
 tests/integration/test_merchant_closeout.py | 7 ++++++-
 3 files changed, 10 insertions(+), 4 deletions(-)
```

## 1. What changed

Apply the same core transaction visibility rule to public lookup and reversal.

## 2. Why

A public reversal request could confirm a scoped transaction ID through its response even though the public lookup hid it.

## 3. How it works

Check transaction kind before returning a reversal outcome. Public core records retain their existing reversal eligibility and error behavior.

## 4. How it was verified

The added HTTP assertion reproduced a 422 response for a known merchant capture and checks for the same 404 as public lookup after the fix.

## 5. Risks, edge cases, and what could break

Internal merchant inspection uses its owning service. Existing core reversal records still return the expected validation error when re-reversed.

## 6. Rollback / how to revert safely

Restore only with an equivalent public visibility check. No ledger state is migrated.

## 7. Traceability row

NFR-3 and FR-4 → [#8](https://github.com/Jdsb06/SELab_project/issues/8) → proposed closeout PR → [HTTP regression](../../tests/integration/test_merchant_closeout.py) → local-check → PENDING-HUMAN: Visibility review.

## 8. Suggested owner and Conventional Commit message

Suggested owner D. fix(api): align public lookup and reversal visibility.
