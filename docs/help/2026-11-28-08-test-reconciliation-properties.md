# Reconciliation properties

```text
.../integration/test_reconciliation_properties.py  | 40 ++++++++++++++++++++++
 1 file changed, 40 insertions(+)
```

## 1. What changed

Generate bounded two-wallet transfer schedules and verify independent balance calculations and detection of stored-balance drift.

## 2. Why

FR-5, TQ-3 and TQ-8 need confidence over multiple transaction sequences.

## 3. How it works

Two funded wallets execute varied direction and amount combinations. Compare the committed reconciliation to a small in-memory model, then perturb one stored balance in the temporary database.

## 4. How it was verified

Hypothesis runs 24 generated examples with up to 12 transfers each. Each example asserts equal totals, wallet balances and single-account drift detection.

## 5. Risks, edge cases, and what could break

The generator targets balanced two-wallet sequences. Existing deterministic cases cover mixed currencies and malformed posting evidence.

## 6. Rollback / how to revert safely

Revert the test file if replaced by equivalent or stronger coverage. It changes no production state.

## 7. Traceability row

FR-5 → [#5](https://github.com/Jdsb06/SELab_project/issues/5) → proposed closeout PR → [property test](../../tests/integration/test_reconciliation_properties.py) → simulate-transfer → PENDING-HUMAN: Review generated reconciliation evidence.

## 8. Suggested owner and Conventional Commit message

Suggested owner A. test(ledger): compare reconciliation against generated balances.
