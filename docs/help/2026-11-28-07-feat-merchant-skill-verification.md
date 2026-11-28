# Merchant skill verification

```text
scripts/local_check.py                      |  25 ++++++-
 scripts/simulate_transfer.py                | 106 ++++++++++++++++++++++++++--
 skills/local-check/SKILL.md                 |   5 +-
 skills/simulate-transfer/SKILL.md           |   6 +-
 tests/integration/test_simulate_transfer.py |   7 ++
 5 files changed, 139 insertions(+), 10 deletions(-)
```

## 1. What changed

Add opt-in simulated merchant verification and dashboard bundle smoke checks. Keep both default core skills available.

## 2. Why

The Day 5 handoff left the simulated Stripe workflow and local-check v2 pending.

## 3. How it works

The merchant skill uses a temporary ledger and real localhost HTTP for authorization, capture replay, refund, payout and reconciliation. The dashboard smoke verifies the served bundle and CSP.

## 4. How it was verified

The merchant skill has an integration assertion for exact capture replay and conserved totals. Run both modes and the strict skill validator before the walkthrough.

## 5. Risks, edge cases, and what could break

Install locked frontend dependencies before running local-check --dashboard. All generated credentials and test databases are session-local.

## 6. Rollback / how to revert safely

Use the core default modes or revert the opt-in runners. No data migration is needed.

## 7. Traceability row

SK-1/SK-2 → [#12](https://github.com/Jdsb06/SELab_project/issues/12), [#13](https://github.com/Jdsb06/SELab_project/issues/13) → proposed closeout PR → [skill integration test](../../tests/integration/test_simulate_transfer.py) → PENDING-HUMAN: Record team-run evaluations.

## 8. Suggested owner and Conventional Commit message

Suggested owner A. feat(skills): verify simulated merchant and dashboard workflows.
