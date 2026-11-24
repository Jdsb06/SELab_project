# Day 3 core traceability

This supplements the [requirements traceability matrix](https://github.com/Jdsb06/SELab_project/blob/65cae45bdf4a8598ede9d04e3a905085dd70f990/docs/traceability.md)
on the Stage 2 integration path. Track the Day 3 core separately from FR-4, FR-5
and the optional merchant extensions.

| Requirement | Issues | Implementation and verification |
| --- | --- | --- |
| FR-1 users, wallets, and recorded opening balance | [#1](https://github.com/Jdsb06/SELab_project/issues/1), [#58](https://github.com/Jdsb06/SELab_project/issues/58) | [Wallet adapters](../../app/api/contracts.py), [seed CLI](../../app/cli.py), [end-to-end](../../tests/e2e/test_wallet_workflows.py), [seed gating](../../tests/integration/test_seed.py) |
| FR-2 transfer and replay, NFR-4 restart durability | [#2](https://github.com/Jdsb06/SELab_project/issues/2), [#9](https://github.com/Jdsb06/SELab_project/issues/9) | [Ledger service](../../app/application/ledger.py), [SQLite persistence](../../app/providers/sqlite/ledger.py), [ADR 0004](../adr/0004-idempotency.md), [reopen and exact replay](../../tests/e2e/test_wallet_workflows.py) |
| FR-3 concurrency, NFR-1 bounded workloads | [#3](https://github.com/Jdsb06/SELab_project/issues/3), [#6](https://github.com/Jdsb06/SELab_project/issues/6), [#20](https://github.com/Jdsb06/SELab_project/issues/20) | [ADR 0002](../adr/0002-sqlite-wal.md), [thread and process tests](../../tests/integration/test_concurrency.py), [measured result](results/concurrency-2026-11-24.md) |
| NFR-2, TQ-2 atomic rollback and nonnegative wallets | [#7](https://github.com/Jdsb06/SELab_project/issues/7), [#18](https://github.com/Jdsb06/SELab_project/issues/18) | [Failure after entry insert](../../tests/integration/test_atomic_transfer.py), [transaction boundaries](../../tests/providers/test_transactions.py) |
| NFR-3, TQ-3 and TQ-4 request and API checks | [#8](https://github.com/Jdsb06/SELab_project/issues/8), [#19](https://github.com/Jdsb06/SELab_project/issues/19), [#20](https://github.com/Jdsb06/SELab_project/issues/20) | [Negative requests](../../tests/security/test_core_api.py), [OpenAPI parity](../../tests/integration/test_contract.py), [FR-1 to FR-3 workflow](../../tests/e2e/test_wallet_workflows.py) |
| TQ-1, TQ-5 and TQ-6 rules, isolation, and exact minor units | [#17](https://github.com/Jdsb06/SELab_project/issues/17), [#21](https://github.com/Jdsb06/SELab_project/issues/21), [#22](https://github.com/Jdsb06/SELab_project/issues/22) | [Hypothesis and int64 rules](../../tests/unit/test_ledger_rules.py), [AST guard](../../tools/check_domain_money.py), [fresh DB fixture](../../tests/conftest.py) |
