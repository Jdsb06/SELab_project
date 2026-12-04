# Stage 3 defect log

| Defect | Failing evidence | Fix | Retained regression |
| --- | --- | --- | --- |
| [#63 — non-root image cannot initialize SQLite](https://github.com/Jdsb06/SELab_project/issues/63) | After [PR #61](https://github.com/Jdsb06/SELab_project/pull/61) merged, the [main image smoke](https://github.com/Jdsb06/SELab_project/actions/runs/45450945343) failed at startup with SQLite's unable-to-open-database error. | Commit `70a9b8b` configures `/var/lib/ledger/ledger.sqlite` and creates its directory for UID 10001. | [Image smoke](../../scripts/smoke-image.sh) requires the non-root server to start, create a wallet, and read it back. Record the hosted run before closing the issue. |

The pre-merge suite also caught a currency-error ordering regression during the
reversal refactor. The existing [negative API test](../../tests/security/test_core_api.py)
requires currency validation before checking funds. The reversal commit retains
that ordering and keeps the failed idempotency claim from persisting.

The merchant authorization migration initially omitted the existing
`payment_intents.created_at` default. Seven retained provider tests rejected
otherwise valid legacy inserts. The new
`test_authorization_migration_preserves_legacy_rows_and_defaults` reproduced
that failure before restoring `DEFAULT CURRENT_TIMESTAMP` in migration 0002.
The original migration checksum is unchanged, existing rows retain their
metadata, and the regression checks both row preservation and new inserts.

## Day 7 defects

| ID | Severity and status | Root cause and observed failure | Fix | Retained regression |
| --- | --- | --- | --- | --- |
| D7-01 | Medium, fixed locally | Ledger sessions used a writable SQLite connection with no SQL authorizer. The scratch-schema test executed DDL where the runtime connection was expected to reject it. | `3ee4572` installs a SQLite authorizer for runtime sessions and enables recursive triggers. Migration and maintenance connections retain their explicit administrative scope. | [Runtime schema and committed-history tests](../../tests/providers/test_day7_integrity.py) check disallowed schema actions, immutable rows and unchanged reconciliation. |
| D7-02 | Medium, fixed locally | At randomized seed 7009 with two xdist workers, the health tests ran before fixture-backed API tests. Their ASGI transport skipped startup and inherited app state only when another test had already populated it. Both failed in isolation with a missing `extension_limits` attribute. | `bc76839` uses the shared disposable lifespan fixture for each health test. The 200, JSON body and 405 assertions remain in force. | [Health tests](../../tests/integration/test_health.py) pass independently with `--randomly-seed=7009 -n 2`. The full soak reruns the same seed. |

The red run of the scratch-schema regression failed with “DID NOT RAISE
DatabaseError.” The provider and recovery suites passed after the fix. Independent
review and hosted CI evidence are pending.

## Release tag history

Release CI checks more history than a normal push to `main`. Two merged web
edits, `e3c7ecf` and `08f7cd2`, caused both the help-file check and commit
lint to fail in release mode. [PR #106](https://github.com/Jdsb06/SELab_project/pull/106)
reconciled the current contribution log and help index. The tag audit now
records those two exact historical exceptions and continues checking the
rest of the history. The [regression test](../../tests/unit/test_help_files.py)
proves that a different invalid commit still fails and that ordinary commit
checks still reject the historical commit. The
[release rehearsal](../../scripts/rehearse-release.sh) runs the tag checks
before the remaining release tests.
