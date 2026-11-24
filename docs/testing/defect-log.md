# Stage 3 defect log

| Defect | Failing evidence | Fix | Retained regression |
| --- | --- | --- | --- |
| [#63 — non-root image cannot initialize SQLite](https://github.com/Jdsb06/SELab_project/issues/63) | After [PR #61](https://github.com/Jdsb06/SELab_project/pull/61) merged, the [main image smoke](https://github.com/Jdsb06/SELab_project/actions/runs/45450945343) failed at startup with SQLite's unable-to-open-database error. | Commit `70a9b8b` configures `/var/lib/ledger/ledger.sqlite` and creates its directory for UID 10001. | [Image smoke](../../scripts/smoke-image.sh) requires the non-root server to start, create a wallet, and read it back. Record the hosted run before closing the issue. |

The pre-merge suite also caught a currency-error ordering regression during the
reversal refactor. The existing [negative API test](../../tests/security/test_core_api.py)
requires currency validation before checking funds. The reversal commit retains
that ordering and keeps the failed idempotency claim from persisting.
