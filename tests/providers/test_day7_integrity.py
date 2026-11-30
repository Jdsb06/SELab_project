import json
import sqlite3
from contextlib import closing
from pathlib import Path
from shutil import copy2

import pytest

from app.application.ledger import LedgerService, Transfer
from app.application.reconciliation import reconcile
from app.providers.sqlite import MIGRATIONS, SQLiteProvider, migrate


def test_runtime_connection_rejects_schema_changes(tmp_path: Path) -> None:
    provider = SQLiteProvider(str(tmp_path / "schema.sqlite"))
    provider.initialize()
    with provider.write() as session:
        with pytest.raises(sqlite3.DatabaseError, match="not authorized"):
            session.connection.execute("CREATE TABLE test_only (id INTEGER)")
        with pytest.raises(sqlite3.DatabaseError, match="not authorized"):
            session.connection.execute("PRAGMA writable_schema")
        assert session.connection.execute("PRAGMA foreign_key_check").fetchall() == []


def test_runtime_connection_protects_committed_history(tmp_path: Path) -> None:
    provider = SQLiteProvider(str(tmp_path / "append-only.sqlite"))
    provider.initialize()
    ledger = LedgerService(provider)
    wallet = ledger.create_wallet("INR")
    original = json.loads(ledger.seed(wallet.id, 10).body)
    with provider.write() as session:
        for statement in (
            "UPDATE entries SET amount_minor=amount_minor",
            "DELETE FROM entries",
            "INSERT OR REPLACE INTO entries SELECT * FROM entries LIMIT 1",
        ):
            with pytest.raises(sqlite3.IntegrityError, match="immutable entries"):
                session.connection.execute(statement)
        with pytest.raises(sqlite3.DatabaseError, match="not authorized"):
            session.connection.execute("DROP TRIGGER IF EXISTS entries_no_update")
    assert ledger.transaction(original["id"]) == original
    assert reconcile(provider).status == "ok"


@pytest.mark.parametrize("populated", [False, True])
def test_backup_restore_and_current_migration_preserve_ledger(
    tmp_path: Path, populated: bool
) -> None:
    original = SQLiteProvider(str(tmp_path / "original.sqlite"))
    clone = SQLiteProvider(str(tmp_path / "restored.sqlite"))
    root = tmp_path / "legacy"
    root.mkdir()
    copy2(MIGRATIONS / "0001_initial.sql", root)
    if populated:
        with closing(original.connect()) as connection:
            migrate(connection, root)
            connection.execute("INSERT INTO users (id,name) VALUES ('usr_legacy','Legacy fixture')")
            connection.execute(
                "INSERT INTO accounts (id,user_id,kind,currency) "
                "VALUES ('wal_legacy','usr_legacy','USER_WALLET','INR')"
            )
            connection.execute(
                "INSERT INTO payment_intents (id,merchant_account_id,currency,amount_minor,status) "
                "VALUES ('pi_legacy','wal_legacy','INR',20,'CREATED')"
            )
    original.initialize()
    ledger = LedgerService(original)
    source, target = [ledger.create_wallet("USD").id for _ in range(2)]
    ledger.seed(source, 100)
    payload = Transfer(source, target, "USD", 35)
    stored = ledger.transfer(payload, "backup-replay")
    with closing(original.connect(read_only=True)) as backup, closing(clone.connect()) as target_db:
        backup.backup(target_db)

    clone.initialize()
    restored = LedgerService(clone)
    assert reconcile(clone) == reconcile(original)
    assert reconcile(clone).status == "ok"
    assert restored.wallet(source).balance == 65
    assert restored.wallet(target).balance == 35
    assert restored.transfer(payload, "backup-replay") == stored
    assert restored.transaction(json.loads(stored.body)["id"])["type"] == "TRANSFER"
    with closing(clone.connect(read_only=True)) as connection:
        assert connection.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
        assert connection.execute("SELECT COUNT(*) FROM schema_migrations").fetchone() == (
            len(list(MIGRATIONS.glob("*.sql"))),
        )
        if populated:
            assert connection.execute(
                "SELECT id,amount_minor,status FROM payment_intents"
            ).fetchall() == [("pi_legacy", 20, "CREATED")]
