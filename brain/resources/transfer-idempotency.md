---
title: Transfer Idempotency
type: research
created: 2026-11-24
requirements: [FR-2, NFR-4, TQ-4]
sources:
  - "https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_prevent_interaction_failure_idempotent.html"
  - "https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Idempotency-Key"
  - "docs/adr/0004-idempotency.md"
  - "https://github.com/Jdsb06/SELab_project/blob/af36960/tests/e2e/test_wallet_workflows.py"
---

# Transfer Idempotency

## Research question

How does our ledger let an app retry a transfer safely after a timeout, a restart, or two requests arriving at about the same time?

## What the sources explain

If the app times out, it only knows that the response did not arrive. The transfer might already have gone through. The app sends an idempotency key so the API can recognize a retry of the same transfer. AWS explains the retry pattern, and MDN explains how to send the key in the `Idempotency-Key` header. In our ledger, FR-2 requires replay to work across restarts and concurrent requests. [AWS reliability guidance](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_prevent_interaction_failure_idempotent.html) · [MDN header reference](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Idempotency-Key)

## My example

Alice starts with 1,000 paise and Bob starts with 0. Alice sends 250 paise with the key `transfer-001`. The transfer commits, leaving Alice with 750 paise and Bob with 250, but the app times out before it gets the response.

- **Same key and same details.** The API finds the completed record and returns the original success response, including the same transaction ID. The balances stay at 750 and 250 paise.
- **Same key and a different amount.** If the app sends 300 paise with `transfer-001`, the request hash differs. The API returns `409 idempotency_conflict`, and the balances stay the same.
- **New key and the same amount.** If the app accidentally retries with `transfer-002`, the API treats it as a new transfer. If both requests succeed, Alice and Bob each have 500 paise. The app should keep the original key for every retry of that transfer.

## Why we save the key and the transfer together

The ledger looks up the key within its scope, which identifies the operation and who it belongs to where authentication applies. The record stores a hash of the validated transfer details, its status, and the original status code and response body once it completes.

The money movement and its saved result belong in one SQLite transaction. If it commits, both survive a restart. If it rolls back, both writes are undone and a retry can still attempt the transfer. If we saved the transfer first and crashed before saving the result, the retry could look new and move the money again.

When two identical requests arrive together, the second waits for SQLite's write lock. If the first commits and the second gets the lock in time, the second reads the completed record and returns the saved response. If the wait runs out, the API returns a retryable `503 database_busy`. The client can retry with the same key and transfer details. The lock controls which writer can proceed. The idempotency record identifies a retry. Balanced debit and credit entries keep each transfer balanced, including two genuine transfers with different keys. [ADR 0004](../../docs/adr/0004-idempotency.md) · [[resources/sqlite-concurrency]]

## Test evidence

The replay test starts a new app session against the same database, sends the same transfer again, and checks that the status and response body match the original. It then changes the amount and checks for a 409. The final balances are 750 and 250 paise, and the database contains one seed transaction and one transfer. The rollback test covers a failure after entries have been written and verifies that the key is safe to retry. The concurrency suite exercises simultaneous requests using the same key. [Replay test](https://github.com/Jdsb06/SELab_project/blob/af36960/tests/e2e/test_wallet_workflows.py#L14) · [Rollback test](https://github.com/Jdsb06/SELab_project/blob/af36960/tests/integration/test_atomic_transfer.py#L35) · [Concurrency tests](https://github.com/Jdsb06/SELab_project/blob/af36960/tests/integration/test_concurrency.py)

## Related work

- [FR-2 transfer replay, issue #2](https://github.com/Jdsb06/SELab_project/issues/2)
- [Day 3 ledger core, PR #61](https://github.com/Jdsb06/SELab_project/pull/61)
