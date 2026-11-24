# Day three ledger core

```text
.env.example                              |   4 +-
 app/api/contracts.py                      |  40 +++--
 app/application/ledger.py                 | 197 +++++++++++++++++++++++++
 app/cli.py                                |  49 +++++++
 app/main.py                               | 107 +++++++++++---
 app/providers/interfaces.py               |  66 ++++++++-
 app/providers/sqlite/__init__.py          |  84 +++++++++--
 app/providers/sqlite/ledger.py            | 116 +++++++++++++++
 openapi.yaml                              |   4 +-
 scripts/run_concurrency.py                | 233 ++++++++++++++++++++++++++++++
 tests/conftest.py                         |  17 +++
 tests/e2e/test_wallet_workflows.py        |  61 ++++++++
 tests/integration/test_atomic_transfer.py | 114 +++++++++++++++
 tests/integration/test_concurrency.py     |  72 +++++++++
 tests/integration/test_contract.py        |  63 ++++----
 tests/integration/test_seed.py            |  64 ++++++++
 tests/providers/test_transactions.py      |  47 ++++++
 tests/security/test_core_api.py           |  87 +++++++++++
 18 files changed, 1347 insertions(+), 78 deletions(-)
```

## 1. What changed

Implemented wallet creation and reads, demo-only seed funding, and idempotent transfers. Added SQLite units of work, request IDs and problem responses. Extended the API, restart, rollback, and parallel workload tests.

## 2. Why

A balance check followed by an unprotected update can spend the same money twice. An idempotency claim committed separately from the transfer can leave a key stuck after a crash.

## 3. How it works

Acquire `BEGIN IMMEDIATE` before reading balances or claiming the key. Use one connection for the claim, postings, balances, event and completed response. Wait under one bounded writer budget and retry only lock acquisition. A SHA-256 fingerprint over the validated canonical payload distinguishes exact replays from changed requests. Replays return the stored status and response without posting again. Seed uses the same posting path and requires an unused wallet and demo-only CLI settings.

## 4. How it was verified

Passed `make check`, strict vault/skill checks, OpenAPI equality and a real curl wallet–seed–transfer run. Tests prove rollback after inserting entries, restart replay and same-key contention across threads and processes.

## 5. Risks, edge cases, and what could break

SQLite WAL still has one writer. The server returns a retryable error when writer acquisition times out. Unexpected persisted in-flight keys need diagnosis. The seed gate assumes a disposable local database. Reversal and reconciliation implementation belong to separate work.

## 6. Rollback / how to revert safely

Revert the API and provider code together. Preserve committed ledger entries, keys and balances. The migration schema is the existing Stage 2 schema and no history rewrite is required.

## 7. Traceability row

| Requirement | Issues | Tests | Evidence |
| --- | --- | --- | --- |
| FR-1 through FR-3, NFR-1 and NFR-2 | [#1](https://github.com/Jdsb06/SELab_project/issues/1), [#2](https://github.com/Jdsb06/SELab_project/issues/2), [#3](https://github.com/Jdsb06/SELab_project/issues/3), [#18](https://github.com/Jdsb06/SELab_project/issues/18), [#58](https://github.com/Jdsb06/SELab_project/issues/58) | [End-to-end](../../tests/e2e/test_wallet_workflows.py), [rollback](../../tests/integration/test_atomic_transfer.py), [parallel workloads](../../tests/integration/test_concurrency.py) | [ADR 0002](../adr/0002-sqlite-wal.md), [ADR 0004](../adr/0004-idempotency.md), [SQLite evidence](../../brain/resources/sqlite-concurrency.md) |

## 8. Suggested owner and Conventional Commit message

Day 3 lead Jdsb06. Commit subject `feat(ledger): implement wallets seed and atomic transfers`.
