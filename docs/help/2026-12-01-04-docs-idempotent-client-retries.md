# Idempotent client retries

```text
docs/api/contract.md                |  2 ++
 docs/api/idempotency-and-retries.md | 33 +++++++++++++++++++++++++++++++++
 2 files changed, 35 insertions(+)
```

## 1. What changed

The API contract now links a client guide for key generation, successful replay, uncertain outcomes and the retryable failure codes. The guide separately covers unkeyed wallet creation.

## 2. Why

FR-2 and NFR-4 require one financial result across replay and restart. Client retries with a new key can create a new operation; treating every conflict as transient can also hide an input mistake. The guide uses the existing distinct response codes to distinguish the cases.

## 3. How it works

Clients retain key and payload until the result is known. On a retryable response, honor the retry hint within a bounded budget and replay the same scope. Stop on a changed-payload conflict. Use the stable transaction ID to identify the original operation and the request ID to identify a particular attempt.

## 4. How it was verified

`pytest -q tests/integration/test_atomic_transfer.py tests/integration/test_merchant_closeout.py tests/e2e/test_wallet_workflows.py` passed 10 tests covering outcomes including rollback, contention, rate limiting, replay and restart. The repository Markdown renderer verified the source links.

## 5. Risks, edge cases, and what could break

A retry budget can expire before the result is known. Keep the original key and attempt IDs for follow-up. Keep credential values out of reports, which can use the generated request IDs.

## 6. Rollback / how to revert safely

Revert the commit to remove the guide and its contract link. Retry behavior and retained key records are independent of this documentation.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| FR-2, NFR-4, EXT-8 | [#2](https://github.com/Jdsb06/SELab_project/issues/2), [#9](https://github.com/Jdsb06/SELab_project/issues/9) | PENDING-HUMAN: Link the operator guide review. | [Atomic transfer tests](../../tests/integration/test_atomic_transfer.py) | [simulate-transfer](../../skills/simulate-transfer/SKILL.md) | [[resources/transfer-idempotency]] |

## 8. Suggested owner and Conventional Commit message

Suggested owner D for the transfer retry contract with B reviewing the shared error behavior. Commit `docs(api): explain safe retries for keyed operations`.
