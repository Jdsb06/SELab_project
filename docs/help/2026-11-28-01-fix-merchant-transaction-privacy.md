# Merchant transaction privacy

```text
app/api/contracts.py                        |  2 +-
 app/application/ledger.py                   |  6 ++--
 tests/integration/test_merchant_closeout.py | 46 +++++++++++++++++++++++++++++
 3 files changed, 51 insertions(+), 3 deletions(-)
```

## 1. What changed

Restrict the public transaction lookup to committed transfers, seeds and reversals.

## 2. Why

The merchant prerequisites make captures and refunds real. Their transaction IDs previously allowed public reads of merchant and payer postings, including after disabling the extensions.

## 3. How it works

The public HTTP adapter opts into the core transaction-kind restriction. Merchant services continue to use their ownership checks and internal ledger records.

## 4. How it was verified

The new HTTP regression reproduced a 200 response for a committed merchant capture. After the fix it asserts 404 with extensions enabled and disabled.

## 5. Risks, edge cases, and what could break

The core reversal route already restricts mutation to transfers and seed records. Merchant transactions require extension-specific inspection.

## 6. Rollback / how to revert safely

Revert this commit only alongside removing or replacing public access to merchant records. No data migration is involved.

## 7. Traceability row

NFR-3 and EXT-1 → [#8](https://github.com/Jdsb06/SELab_project/issues/8) → proposed closeout PR → [merchant privacy regression](../../tests/integration/test_merchant_closeout.py) → local-check → PENDING-HUMAN: Review the merchant visibility boundary.

## 8. Suggested owner and Conventional Commit message

Suggested owner D. fix(api): keep merchant postings out of public lookup.
