# Day7 storage integrity

```text
app/providers/sqlite/__init__.py       | 30 +++++++++++
 tests/providers/test_day7_integrity.py | 92 ++++++++++++++++++++++++++++++++++
 2 files changed, 122 insertions(+)
```

## 1. What changed

fix(sqlite): restrict runtime connections to ledger operations.

## 2. Why

Exercise the Day 7 acceptance criteria for FR-4, NFR-2/4/5 and TQ-8.

## 3. How it works

Install the SQL authorizer after runtime connection setup. Restore a backup into a fresh SQLite file and validate migrated records, replay and reconciliation.

## 4. How it was verified

A scratch DDL regression failed before the new authorizer. Then 153 provider and recovery tests passed, including runtime append-only guards, online backups and migrated fixture restoration.

## 5. Risks, edge cases, and what could break

New runtime SQL may need an explicit review of the allowlist. Migration and maintenance use their existing connections.

## 6. Rollback / how to revert safely

Revert this commit together with any later changes that depend on it.

## 7. Traceability row

FR-4, NFR-2/4/5 and TQ-8 · docs/traceability.md · docs/testing/ · local-check · PENDING-HUMAN: record independent review.

## 8. Suggested owner and Conventional Commit message

Owner C. `fix(sqlite): restrict runtime connections to ledger operations`.
