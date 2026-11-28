# Account statements

```text
app/api/contracts.py                        |   14 -
 app/extensions/config.py                    |    4 +-
 app/extensions/history.py                   |   59 ++
 app/extensions/history_api.py               |   65 ++
 app/main.py                                 |    4 +
 app/providers/interfaces.py                 |   21 +-
 app/providers/sqlite/ledger.py              |   48 ++
 docs/api/contract.md                        |    4 +-
 docs/design/account-statements.md           |   23 +
 docs/user-guide-dashboard.md                |   14 +-
 frontend/src/AccountStatement.tsx           |  158 ++++
 frontend/src/Ledger.tsx                     |   59 +-
 frontend/src/generated.ts                   |  443 ++++++++++-
 frontend/src/pages.test.tsx                 |   32 +-
 openapi.yaml                                | 1069 +++++++++++++++++++++------
 tests/integration/test_merchant_closeout.py |   69 ++
 16 files changed, 1756 insertions(+), 330 deletions(-)
```

## 1. What changed

Implement paginated wallet history and merchant statements across the API, provider, and UI.

## 2. Why

EXT-7 and EXT-9 require bounded filtered results with exact running balances.

## 3. How it works

Authorize the account, compute cumulative signed posting deltas in booking order, then apply the requested period, kind and bounded cursor. The dashboard renders each balance without floating-point conversion.

## 4. How it was verified

The HTTP regression covers payout and capture history, wallet balances, date and type filters, scoped cursors, and another merchant's denial. OpenAPI drift checks cover the route contract.

## 5. Risks, edge cases, and what could break

Each page uses a current committed snapshot. New append-only records can appear when reading later pages. Wallet history requires the admin key because its rows may include merchant-related activity.

## 6. Rollback / how to revert safely

Disable history at startup to remove both routes without altering ledger entries.

## 7. Traceability row

EXT-7 → [#44](https://github.com/Jdsb06/SELab_project/issues/44) → proposed closeout PR → [statement test](../../tests/integration/test_merchant_closeout.py) → local-check → PENDING-HUMAN: Statement ordering, filters, and access decision.

## 8. Suggested owner and Conventional Commit message

Suggested owner C. feat(history): add scoped statements and running balances.
