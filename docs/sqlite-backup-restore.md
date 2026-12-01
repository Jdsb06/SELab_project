# SQLite backup and restore

Use SQLite's online backup command to take a consistent snapshot of a running
ledger, including committed pages still in its write-ahead log. A plain file
copy of a running database can omit committed entries and idempotency records.
Run these commands from the repository root with SQLite 3.37 or later and
the [Python environment](../README.md#setup) installed.

## Back up and verify

Set `source_db` to the database path used by the API. For Docker, use the
host's mounted data directory and an account with sufficient permissions.

```sh
source_db=/path/to/ledger.sqlite
backup_dir=$(mktemp -d /tmp/ledger-backup.XXXXXXXX)
backup_db="$backup_dir/ledger.sqlite"
test -f "$source_db" &&
  sqlite3 -batch -bail -readonly "$source_db" ".timeout 5000" ".backup '$backup_db'"
```

Stop if the backup command exits nonzero. Set DELETE journal mode on the
private backup copy so it can open read-only without WAL sidecar files. Confirm
the first command prints `delete`, the integrity check prints `ok`, the
foreign-key check prints no rows, and ledger reconciliation exits 0.

```sh
sqlite3 -batch -bail "$backup_db" 'PRAGMA journal_mode=DELETE;'
sqlite3 -batch -bail -readonly "$backup_db" 'PRAGMA integrity_check;' 'PRAGMA foreign_key_check;'
.venv/bin/python -m scripts.reconcile_cli --database "$backup_db"
```

Record the time in UTC, deployment revision, and reconciliation result. Keep
the verified backup in access-controlled storage with the same protections as
the live ledger. It contains financial history and credential digests. Recover
environment-provided credentials, signing material and feature settings
separately through the operator's credential store.

## Restore into a fresh directory

Create a fresh copy and repeat the checks. The fresh directory prevents
an unrelated WAL or shared-memory file from attaching to the restored copy.

```sh
restore_dir=$(mktemp -d /tmp/ledger-restore.XXXXXXXX)
restore_db="$restore_dir/ledger.sqlite"
sqlite3 -batch -bail -readonly "$backup_db" ".timeout 5000" ".backup '$restore_db'"
sqlite3 -batch -bail -readonly "$restore_db" 'PRAGMA integrity_check;' 'PRAGMA foreign_key_check;'
.venv/bin/python -m scripts.reconcile_cli --database "$restore_db"
```

Keep the original database directory for rollback. For a real cutover, stop
the API and webhook worker, point their `LEDGER_DATABASE` at the verified
copy, and restart the API. Check `/health`, authenticated reconciliation, and
one known wallet balance. A restored snapshot can contain pending deliveries.
Check the [delivery runbook](design/webhook-delivery.md) before starting the worker.
If checks fail, stop the new processes and set the original database path
again. Once writes resume, check for changes on both ledgers before switching.
