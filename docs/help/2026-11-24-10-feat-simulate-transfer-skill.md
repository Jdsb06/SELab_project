# Simulate transfer skill

```text
scripts/local_check.py                      |  56 ++++----
 scripts/simulate_transfer.py                | 191 ++++++++++++++++++++++++++++
 skills/simulate-transfer/SKILL.md           |  23 ++++
 skills/simulate-transfer/evals/cases.yaml   |   9 ++
 skills/simulate-transfer/scripts/run.py     |   9 ++
 tests/integration/test_reversals.py         |  23 +++-
 tests/integration/test_seed.py              |  24 ++++
 tests/integration/test_simulate_transfer.py |  40 ++++++
 8 files changed, 346 insertions(+), 29 deletions(-)
```

## 1. What changed

Added a live `simulate-transfer` skill with repeatable success and failure evaluations. Shared the local server helpers with local-check. Added seed rollback and parallel same-key reversal regressions.

## 2. Why

Stage 3 needs evidence from the real HTTP workflow. A replay or a second reversal must not produce another financial effect, even when requests overlap.

## 3. How it works

Start a loopback server on a disposable database, create two wallets, seed through the CLI, then send the keyed transfer and an exact replay. Run two concurrent transfers using distinct keys. Verify stored and independently derived balances in the authenticated reconciliation report. The server is stopped and the temporary directory is cleaned up in all outcomes.

## 4. How it was verified

The missed-module regression initially failed. The completed skill passed all six steps, reported balances 550 and 450, and rejected a deliberately mismatching reconciliation response in tests. The full suite passed 184 tests with 95.65% overall coverage.

## 5. Risks, edge cases, and what could break

The skill uses a bounded local startup and HTTP timeouts. Reconciliation disagreement or replay drift returns a failure. The workload uses fixed, sufficient demo balances.

## 6. Rollback / how to revert safely

The skill and test changes may be reverted without touching real ledger data. Their fixture database is created only for the duration of the run.

## 7. Traceability row

| Requirements | Issues | Evidence |
| --- | --- | --- |
| SK-1, TQ-2, TQ-7 | [#12](https://github.com/Jdsb06/SELab_project/issues/12), [#18](https://github.com/Jdsb06/SELab_project/issues/18), [#23](https://github.com/Jdsb06/SELab_project/issues/23) | [Skill](../../skills/simulate-transfer/SKILL.md), [Live evaluation](../../tests/integration/test_simulate_transfer.py), [SQLite note](../../brain/resources/sqlite-concurrency.md) |

## 8. Suggested owner and Conventional Commit message

Jdsb06. Commit subject `feat(skills): verify transfers on a disposable ledger`.
