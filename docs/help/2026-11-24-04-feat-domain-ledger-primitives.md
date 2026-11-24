# Domain ledger primitives

```text
Makefile                        |  1 +
 app/domain/ledger.py            | 67 +++++++++++++++++++++++++++++
 tests/unit/test_ledger_rules.py | 93 +++++++++++++++++++++++++++++++++++++++++
 tools/check_domain_money.py     | 31 ++++++++++++++
 4 files changed, 192 insertions(+)
```

## 1. What changed

Added checked money, immutable postings and balanced transactions. Added Hypothesis regressions and a Python AST gate in the lint target.

## 2. Why

FR-3 and TQ-6 require exact minor units and explicit overflow handling. SQL column type checks alone cannot enforce accounting totals or prevent a value from being converted before storage.

## 3. How it works

The Money value object checks type, currency and the signed 64-bit range. Arithmetic returns another checked value. A transaction accepts positive postings in one currency and compares their exact debit and credit totals.

## 4. How it was verified

Ran the domain tests with Python 3.12, including the decimal presentation demonstration, int64 boundaries, commutativity and conservation properties. The AST test rejects binary floating-point literals and names.

## 5. Risks, edge cases, and what could break

Cross-currency arithmetic, booleans, unbalanced entries and int64 overflow fail before persistence. Future multi-currency operations need an explicit design.

## 6. Rollback / how to revert safely

Revert the money implementation with its dependent ledger code if needed. The value objects do not migrate or modify data by themselves.

## 7. Traceability row

| Requirement | Issues | Tests | Evidence |
| --- | --- | --- | --- |
| TQ-1, TQ-6, NFR-2 | [#17](https://github.com/Jdsb06/SELab_project/issues/17), [#22](https://github.com/Jdsb06/SELab_project/issues/22), [#7](https://github.com/Jdsb06/SELab_project/issues/7) | [Money and ledger tests](../../tests/unit/test_ledger_rules.py) | [ADR 0003](../adr/0003-minor-units.md) |

## 8. Suggested owner and Conventional Commit message

Day 3 lead Jdsb06. Commit subject `feat(domain): enforce exact minor-unit accounting`.
