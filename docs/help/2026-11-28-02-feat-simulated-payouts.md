# Simulated payouts

```text
app/api/contracts.py                        |  18 +-
 app/extensions/config.py                    |   4 +-
 app/extensions/payout_api.py                |  31 ++
 app/extensions/payouts.py                   |  74 +++++
 app/main.py                                 |   4 +
 docs/api/contract.md                        |   2 +-
 docs/design/payout-settlement.md            |  22 ++
 docs/user-guide-dashboard.md                |  15 +-
 frontend/src/App.tsx                        |   5 +-
 frontend/src/Panels.tsx                     |  22 +-
 frontend/src/Payouts.tsx                    | 108 +++++++
 frontend/src/generated.ts                   | 406 ++++++++++++++++++++++-
 frontend/src/pages.test.tsx                 |  32 +-
 openapi.yaml                                | 482 +++++++++++++++++++++++++++-
 tests/integration/test_merchant_closeout.py |  40 +++
 15 files changed, 1203 insertions(+), 62 deletions(-)
```

## 1. What changed

Add simulated payout creation and status inspection in the backend, OpenAPI and dashboard.

## 2. Why

EXT-5 needs inspectable ledger settlement rather than a disabled payout control.

## 3. How it works

Authenticate the merchant, atomically debit its account and credit a server-selected settlement account, and persist the successful response for exact replay. Inspect only the caller's payouts.

## 4. How it was verified

The HTTP regression proves identical replay, changed-key-payload rejection, low funds and currency validation, ownership isolation and inspection after restart. The component test exercises request, retry and inspect.

## 5. Risks, edge cases, and what could break

The simulated payout settles synchronously. Provider or ledger failures roll back; a client with an uncertain outcome should retry with the original payload and key.

## 6. Rollback / how to revert safely

Disable payouts at startup to remove access while preserving the immutable entries. Never delete committed postings to undo a payout.

## 7. Traceability row

EXT-5 → [#42](https://github.com/Jdsb06/SELab_project/issues/42) → proposed closeout PR → [HTTP regression](../../tests/integration/test_merchant_closeout.py) → local-check → PENDING-HUMAN: Payout decision and results.

## 8. Suggested owner and Conventional Commit message

Suggested owner D. feat(payouts): settle simulated merchant payouts.
