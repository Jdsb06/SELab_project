# Sqlite backup restore

```text
README.md                     |  2 ++
 docs/sqlite-backup-restore.md | 58 +++++++++++++++++++++++++++++++++++++++++++
 2 files changed, 60 insertions(+)
```

## 1. What changed

The new SQLite backup and restore runbook gives operators a live snapshot procedure, integrity and reconciliation checks, and a cutover and rollback sequence. README links it beside the persistent-volume instructions.

## 2. Why

NFR-4 requires persistent history and successful replay after restart. A raw copy of a live WAL database can miss recent commits. SQLite's online backup reads one consistent committed snapshot and the ledger's own reconciliation checks the recovered records.

## 3. How it works

Use the online backup command with a read-only source and a fresh destination. Normalize the private copy to DELETE journal mode for portable read-only verification, run both SQLite checks, then reconcile. Restore into another fresh directory, check again, and change the deployment's database path only while writers are stopped.

## 4. How it was verified

Rehearsed the documented `sqlite3 -readonly` backup and `scripts.reconcile_cli` against a disposable ledger with an existing reader retaining committed WAL pages. Both SQLite checks passed. The restored copy produced identical reconciliation, exact keyed replay, and unchanged balances of 75 and 25 paise. `python -m tools.check_docs` passed.

## 5. Risks, edge cases, and what could break

Restores are point-in-time. Replayed webhook deliveries may duplicate an earlier send and environment-provided credentials require separate recovery. A rollback after resume needs a comparison of any writes accepted since cutover.

## 6. Rollback / how to revert safely

Revert this commit to remove the runbook and its README link. The operator rollback procedure preserves the original database directory while checking the restored copy.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| NFR-4, SE-7 | [#9](https://github.com/Jdsb06/SELab_project/issues/9), [#31](https://github.com/Jdsb06/SELab_project/issues/31) | PENDING-HUMAN: Link the operator guide review. | [Existing restart and replay acceptance](../../tests/e2e/test_wallet_workflows.py) plus the backup rehearsal above | [simulate-transfer](../../skills/simulate-transfer/SKILL.md) | PENDING-HUMAN: Record a recovery drill with pre- and post-restore reconciliation. |

## 8. Suggested owner and Conventional Commit message

Suggested owner D with C reviewing the provider behavior. Commit `docs(ops): document verified SQLite backup and restore`.
