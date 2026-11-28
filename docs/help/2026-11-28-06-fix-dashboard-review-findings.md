# Dashboard review findings

```text
frontend/e2e/dashboard.spec.ts       | 50 +++++++++++++++++++++++++++++++++++-
 frontend/src/App.tsx                 | 19 +++++++++++---
 frontend/src/Ledger.tsx              | 45 ++++++++++++++++++++++----------
 frontend/src/pages.test.tsx          | 19 ++++++++++++++
 tests/e2e/dashboard_server.py        | 45 +++++++++++++++++++++++++++++---
 tests/unit/test_webhook_transport.py | 49 +++++++++++++++++++++++++++++++++++
 6 files changed, 206 insertions(+), 21 deletions(-)
```

## 1. What changed

Bind reversal actions to the current transaction ID, preserve the current page on skip navigation, and exercise the new APIs with real Chromium/Firefox browser flows and isolated fixtures.

## 2. Why

Review reproduced a stale reversal action on a different entered ID. The skip link also changed the selected hash in the dashboard shell.

## 3. How it works

Show transaction actions only for the loaded ID and supported original type. Focus the main region on skip navigation. The browser test funds one disposable merchant and exercises payout, history and delivery replay.

## 4. How it was verified

The component regression failed with the stale button and passed after the fix. The public transport test mocks DNS and networking and checks mixed-address rejection and redirects. The browser suite runs the full extension workflow against local HTTP and an injected receiver.

## 5. Risks, edge cases, and what could break

The dashboard intentionally requires a fresh inspect after changing transaction ID. Corruption fixtures modify only the test-selected wallet.

## 6. Rollback / how to revert safely

Revert the dashboard review commit to restore the previous frontend controls. Test-only fixtures are outside the wheel.

## 7. Traceability row

EXT-9 and FR-4 → [dashboard PR #82](https://github.com/Jdsb06/SELab_project/pull/82) → proposed closeout PR → [browser suite](../../frontend/e2e/dashboard.spec.ts) → local-check → PENDING-HUMAN: Manual walkthrough.

## 8. Suggested owner and Conventional Commit message

Suggested owner B. fix(dashboard): bind transaction actions to the inspected record.
