# Core http acceptance

```text
tests/e2e/test_wallet_workflows.py | 79 +++++++++++++++++++++++++++++++++-----
 tests/integration/test_contract.py | 31 +++++++++++++++
 2 files changed, 101 insertions(+), 9 deletions(-)
```

## 1. What changed

`tests/e2e/test_wallet_workflows.py` shares a seed helper, checks the partly
spent seed reversal, and runs two competing HTTP transfers against one wallet.
`tests/integration/test_contract.py` checks the transaction lookup and
reversal schemas, required idempotency header, and reconciliation security
and error models for both published paths.

## 2. Why

TQ-3 calls for acceptance coverage across FR-1 through FR-5. The sequential
workflow cannot demonstrate the FR-3 race. A provider-only race leaves the HTTP
responses and caller-visible ledger state unverified. The TQ-4 seed rejection
now appears in the full workflow as well as its focused integration coverage.

## 3. How it works

The main workflow seeds 1000 minor units, makes a transfer, restarts the app,
and replays the same request. It checks that the partly spent seed cannot be
reversed. The transfer can be reversed and the balances reconcile. The second
case uses a start barrier for two transfers of 80 against 100 minor units.
It expects one 201 and one 409, a retrievable winning transaction, balances of
20 and 80, and balanced USD ledger totals.

## 4. How it was verified

`make check` passed all 188 tests with 95.60% branch-aware coverage. The two
e2e cases and nine contract cases run directly with `.venv/bin/python -m pytest
-q tests/e2e tests/integration/test_contract.py`. The application behavior was
already present, and this commit adds acceptance assertions for it.

## 5. Risks, edge cases, and what could break

The competing-transfer test uses a fresh temporary SQLite file and a bounded
barrier. A lock timeout or a second successful debit fails the test. The
contract checks depend on the publicly documented security and response models,
so an approved contract change must update the matching assertions.

## 6. Rollback / how to revert safely

A revert touches tests and their help entries. It has no impact on a deployed
service or ledger data. Preserve the FR-3 and TQ-4 acceptance evidence when
replacing either scenario.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| FR-1–FR-5, TQ-3, TQ-4 | [#19](https://github.com/Jdsb06/SELab_project/issues/19), [#20](https://github.com/Jdsb06/SELab_project/issues/20) | [Day 4 acceptance PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Atest%2Fday4-core-acceptance) | [HTTP workflows](../../tests/e2e/test_wallet_workflows.py), [API contract](../../tests/integration/test_contract.py) | [simulate-transfer](../../skills/simulate-transfer/SKILL.md) | PENDING-HUMAN: Record the core HTTP acceptance results and the observed competing-debit outcome. |

## 8. Suggested owner and Conventional Commit message

Suggested owner C (@KINGKK-007) for acceptance evidence and the contract review.
Commit `test(core): verify HTTP audit and concurrency workflows`.
