import sqlite3
from collections.abc import Iterator
from pathlib import Path

import pytest

from app.providers.sqlite import MIGRATIONS, SQLiteProvider, migrate


@pytest.fixture
def db() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(":memory:", isolation_level=None)
    migrate(connection)
    connection.execute("INSERT INTO users(id,name) VALUES ('u','Alice')")
    connection.execute(
        "INSERT INTO accounts(id,user_id,kind,currency) VALUES ('a','u','USER_WALLET','INR')"
    )
    connection.execute("INSERT INTO transactions(id,type,currency) VALUES ('t','TRANSFER','INR')")
    connection.execute("INSERT INTO entries VALUES ('e','t','a','INR','CREDIT',1)")
    yield connection
    connection.close()


def test_fresh_repeat_and_reopen(tmp_path: Path) -> None:
    provider = SQLiteProvider(str(tmp_path / "test.db"))
    provider.initialize()
    with provider.connect() as connection:
        migrate(connection)
        assert connection.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert connection.execute("SELECT count(*) FROM schema_migrations").fetchone()[0] == len(
            list(MIGRATIONS.glob("*.sql"))
        )
        assert connection.execute("SELECT count(*) FROM accounts").fetchone()[0] == 0
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


def test_batch_failure_rolls_back_ddl_and_metadata(tmp_path: Path) -> None:
    (tmp_path / "0001_ok.sql").write_text("CREATE TABLE example (id INTEGER);\n")
    (tmp_path / "0002_bad.sql").write_text("CREATE TABLE another (id INTEGER);\nINVALID SQL;\n")
    with sqlite3.connect(":memory:") as connection:
        with pytest.raises(sqlite3.Error):
            migrate(connection, tmp_path)
        assert (
            connection.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall() == []
        )


def test_checksum_unknown_and_order(tmp_path: Path) -> None:
    path = tmp_path / "0002_ok.sql"
    path.write_text("CREATE TABLE example (id INTEGER);\n")
    with sqlite3.connect(":memory:") as connection:
        migrate(connection, tmp_path)
        path.write_text("CREATE TABLE example (id TEXT);\n")
        with pytest.raises(ValueError, match="modified"):
            migrate(connection, tmp_path)
        path.write_text("CREATE TABLE example (id INTEGER);\n")
        (tmp_path / "0001_early.sql").write_text("SELECT 1;\n")
        with pytest.raises(ValueError, match="out-of-order"):
            migrate(connection, tmp_path)
        path.unlink()
        with pytest.raises(ValueError, match="unknown"):
            migrate(connection, tmp_path)


@pytest.mark.parametrize(
    "name,sql",
    [
        ("bad.sql", "SELECT 1;\n"),
        ("0001_bad.sql", "SELECT 1"),
        ("0001_bad.sql", "COMMIT;\n"),
        ("0001_bad.sql", "-- comment\nCOMMIT;\n"),
    ],
)
def test_invalid_migration(tmp_path: Path, name: str, sql: str) -> None:
    (tmp_path / name).write_text(sql)
    with sqlite3.connect(":memory:") as connection, pytest.raises(ValueError):
        migrate(connection, tmp_path)


def test_duplicate_and_active_transaction(tmp_path: Path) -> None:
    for name in ("0001_one.sql", "0001_two.sql"):
        (tmp_path / name).write_text("SELECT 1;\n")
    with sqlite3.connect(":memory:") as connection:
        with pytest.raises(ValueError, match="duplicate"):
            migrate(connection, tmp_path)
        connection.execute("BEGIN")
        with pytest.raises(ValueError, match="idle"):
            migrate(connection, MIGRATIONS)


@pytest.mark.parametrize("table", ["transactions", "entries"])
@pytest.mark.parametrize("operation", ["UPDATE", "DELETE"])
def test_immutable(db: sqlite3.Connection, table: str, operation: str) -> None:
    sql = f"UPDATE {table} SET id=id" if operation == "UPDATE" else f"DELETE FROM {table}"
    with pytest.raises(sqlite3.IntegrityError, match="immutable"):
        db.execute(sql)
    assert db.execute(f"SELECT count(*) FROM {table}").fetchone()[0] == 1


@pytest.mark.parametrize(
    "sql",
    [
        "INSERT INTO entries VALUES ('bad','t','a','INR','CREDIT',0)",
        "INSERT INTO entries VALUES ('bad','t','a','INR','CREDIT',-1)",
        "INSERT INTO entries VALUES ('bad','t','a','INR','CREDIT',1.5)",
        "INSERT INTO entries VALUES ('bad','t','a','INR','SIDEWAYS',1)",
        "INSERT INTO entries VALUES ('bad','missing','a','INR','CREDIT',1)",
        "INSERT INTO entries VALUES ('bad','t','missing','INR','CREDIT',1)",
        "INSERT INTO entries VALUES ('bad','t','a','USD','CREDIT',1)",
        "UPDATE accounts SET balance=-1 WHERE id='a'",
        "UPDATE accounts SET kind='INVALID' WHERE id='a'",
        "UPDATE accounts SET currency='inr' WHERE id='a'",
        "INSERT INTO accounts(id,kind,currency) VALUES ('b','USER_WALLET','INR')",
        "INSERT INTO accounts(id,user_id,kind,currency) VALUES ('b','absent','MERCHANT','INR')",
        "INSERT INTO transactions(id,type,currency) VALUES ('bad','INVALID','INR')",
        "INSERT INTO transactions(id,type,currency) VALUES ('bad','REVERSAL','INR')",
        "INSERT INTO transactions(id,type,currency) VALUES ('bad','SEED','INR')",
        "INSERT INTO transactions(id,type,currency,reversal_of) VALUES ('bad','TRANSFER','INR','t')",
        "INSERT INTO transactions(id,type,currency,reversal_of) VALUES ('bad','REVERSAL','INR','missing')",
        "INSERT INTO idempotency_keys(key,scope,request_hash,status) VALUES ('','s','x','IN_FLIGHT')",
        "INSERT INTO idempotency_keys(key,scope,request_hash,status) VALUES ('k','s','x','OTHER')",
        "INSERT INTO api_keys(id,role,key_hash) VALUES ('k','MERCHANT','hash')",
        "INSERT INTO events(id,type,payload_json) VALUES ('ev','transfer','bad-json')",
        "INSERT INTO webhook_endpoints(id,merchant_id,url,secret_ref) VALUES ('w','u','http://unsafe','ref')",
        "INSERT INTO webhook_deliveries(id,event_id,endpoint_id) VALUES ('d','missing','missing')",
        "INSERT INTO payment_intents(id,merchant_account_id,currency,amount_minor,status) VALUES ('p','a','INR',0,'CREATED')",
    ],
)
def test_sql_rejections(db: sqlite3.Connection, sql: str) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(sql)


def test_seed_and_reversal_uniqueness(db: sqlite3.Connection) -> None:
    db.execute(
        "INSERT INTO transactions(id,type,currency,seed_account_id) VALUES ('s','SEED','INR','a')"
    )
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            "INSERT INTO transactions(id,type,currency,seed_account_id) VALUES ('s2','SEED','INR','a')"
        )
    db.execute(
        "INSERT INTO transactions(id,type,currency,reversal_of) VALUES ('r','REVERSAL','INR','t')"
    )
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            "INSERT INTO transactions(id,type,currency,reversal_of) VALUES ('r2','REVERSAL','INR','t')"
        )
    db.execute(
        "INSERT INTO accounts(id,kind,currency,balance) VALUES ('system','SYSTEM_FUNDING','INR',-1)"
    )


def test_persistent_scoped_idempotency(db: sqlite3.Connection) -> None:
    values = ("key", "scope", "a" * 64, "IN_FLIGHT")
    db.execute(
        "INSERT INTO idempotency_keys(key,scope,request_hash,status) VALUES (?,?,?,?)", values
    )
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            "INSERT INTO idempotency_keys(key,scope,request_hash,status) VALUES (?,?,?,?)", values
        )
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("UPDATE idempotency_keys SET status='COMPLETED'")
    db.execute(
        "UPDATE idempotency_keys SET status='COMPLETED',status_code=201,response_json='{}',txn_id='t'"
    )
    assert db.execute("SELECT txn_id FROM idempotency_keys").fetchone()[0] == "t"


def test_new_failed_batch_preserves_prior_version(tmp_path: Path) -> None:
    (tmp_path / "0001_good.sql").write_text("CREATE TABLE original (id INTEGER);\n")
    with sqlite3.connect(":memory:") as connection:
        migrate(connection, tmp_path)
        (tmp_path / "0002_bad.sql").write_text("CREATE TABLE pending (id INTEGER);\nBAD;\n")
        with pytest.raises(sqlite3.Error):
            migrate(connection, tmp_path)
        assert connection.execute("SELECT version FROM schema_migrations").fetchall() == [("0001",)]
        assert not connection.execute(
            "SELECT name FROM sqlite_master WHERE name='pending'"
        ).fetchall()


def test_competing_migration_startup(tmp_path: Path) -> None:
    from concurrent.futures import ThreadPoolExecutor

    provider = SQLiteProvider(str(tmp_path / "parallel.db"))
    # Establish WAL before contention: each future opens its own connection.
    provider.initialize()
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(provider.initialize) for _ in range(2)]
        for future in futures:
            future.result(timeout=10)
    connection = provider.connect()
    try:
        assert connection.execute("SELECT count(*) FROM schema_migrations").fetchone()[0] == len(
            list(MIGRATIONS.glob("*.sql"))
        )
    finally:
        connection.close()


@pytest.mark.parametrize(
    "sql",
    [
        "INSERT INTO users(id,name) VALUES ('bad','')",
        "INSERT INTO users(id,name) VALUES (NULL,'name')",
        "INSERT INTO transactions(id,type,currency,reversal_of) VALUES ('bad','REVERSAL','INR','bad')",
        "INSERT INTO transactions(id,type,currency,seed_account_id) VALUES ('bad','TRANSFER','INR','a')",
        "INSERT INTO transactions(id,type,currency,seed_account_id) VALUES ('bad','SEED','INR','absent')",
        "INSERT INTO idempotency_keys(key,scope,request_hash,status) VALUES ('k','s','short','IN_FLIGHT')",
        "INSERT INTO idempotency_keys(key,scope,request_hash,status,response_json,status_code) VALUES ('k','s',printf('%064d',0),'COMPLETED','bad',201)",
        "INSERT INTO idempotency_keys(key,scope,request_hash,status,response_json,status_code) VALUES ('k','s',printf('%064d',0),'COMPLETED','{}',999)",
        "INSERT INTO api_keys(id,role,key_hash) VALUES ('k','OTHER','hash')",
        "INSERT INTO events(id,txn_id,type,payload_json) VALUES ('ev','absent','t','{}')",
    ],
)
def test_additional_constraints(db: sqlite3.Connection, sql: str) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(sql)


@pytest.mark.parametrize("change", ["enabled=2", "merchant_id='absent'"])
def test_endpoint_constraints(db: sqlite3.Connection, change: str) -> None:
    db.execute(
        "INSERT INTO webhook_endpoints(id,merchant_id,url,secret_ref) VALUES ('w','u','https://example.com','ref')"
    )
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(f"UPDATE webhook_endpoints SET {change}")


@pytest.mark.parametrize(
    "change", ["status='OTHER'", "attempts=-1", "attempts=7", "last_status=999"]
)
def test_delivery_constraints(db: sqlite3.Connection, change: str) -> None:
    db.execute("INSERT INTO events(id,type,payload_json) VALUES ('ev','t','{}')")
    db.execute(
        "INSERT INTO webhook_endpoints(id,merchant_id,url,secret_ref) VALUES ('w','u','https://example.com','ref')"
    )
    db.execute("INSERT INTO webhook_deliveries(id,event_id,endpoint_id) VALUES ('d','ev','w')")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(f"UPDATE webhook_deliveries SET {change}")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO webhook_deliveries(id,event_id,endpoint_id) VALUES ('d2','ev','w')")


@pytest.mark.parametrize(
    "change",
    [
        "status='OTHER'",
        "captured_minor=-1",
        "captured_minor=101",
        "refunded_minor=-1",
        "refunded_minor=1",
        "merchant_account_id='absent'",
        "currency='USD'",
    ],
)
def test_intent_constraints(db: sqlite3.Connection, change: str) -> None:
    db.execute(
        "INSERT INTO payment_intents(id,merchant_account_id,currency,amount_minor,status) VALUES ('p','a','INR',100,'CREATED')"
    )
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(f"UPDATE payment_intents SET {change}")


@pytest.mark.parametrize(
    "sql",
    [
        "INSERT OR REPLACE INTO transactions(id,type,currency) VALUES ('t','TRANSFER','INR')",
        "INSERT OR REPLACE INTO entries VALUES ('e','t','a','INR','CREDIT',999)",
    ],
)
def test_replace_cannot_bypass_immutability(db: sqlite3.Connection, sql: str) -> None:
    with pytest.raises(sqlite3.IntegrityError, match="immutable"):
        db.execute(sql)
    assert db.execute("SELECT amount_minor FROM entries WHERE id='e'").fetchone()[0] == 1


def test_missing_migration_bundle_is_not_silent(tmp_path: Path) -> None:
    with sqlite3.connect(":memory:") as connection:
        for directory in (tmp_path, tmp_path / "missing"):
            with pytest.raises(ValueError, match="no SQL"):
                migrate(connection, directory)


@pytest.mark.parametrize("kind", ["SEED", "REVERSAL"])
def test_replace_by_unique_reference_cannot_erase_history(
    db: sqlite3.Connection, kind: str
) -> None:
    column, reference = ("seed_account_id", "a") if kind == "SEED" else ("reversal_of", "t")
    db.execute(
        f"INSERT INTO transactions(id,type,currency,{column}) VALUES ('original',?,'INR',?)",
        (kind, reference),
    )
    with pytest.raises(sqlite3.IntegrityError, match="immutable"):
        db.execute(
            f"INSERT OR REPLACE INTO transactions(id,type,currency,{column}) VALUES ('replacement',?,'INR',?)",
            (kind, reference),
        )
    assert db.execute("SELECT id FROM transactions WHERE id='original'").fetchone() == ("original",)


def test_authorization_migration_preserves_legacy_rows_and_defaults(tmp_path: Path) -> None:
    import shutil
    from contextlib import closing

    old = tmp_path / "legacy"
    old.mkdir()
    shutil.copyfile(MIGRATIONS / "0001_initial.sql", old / "0001_initial.sql")
    provider = SQLiteProvider(str(tmp_path / "upgrade.sqlite"))
    with closing(provider.connect()) as connection:
        migrate(connection, old)
        connection.execute("INSERT INTO users(id,name) VALUES ('mer_legacy','Legacy')")
        connection.execute(
            "INSERT INTO accounts(id,user_id,kind,currency) VALUES ('mac_legacy','mer_legacy','MERCHANT','INR')"
        )
        connection.execute(
            "INSERT INTO payment_intents(id,merchant_account_id,currency,amount_minor,status) VALUES ('pi_legacy','mac_legacy','INR',100,'CREATED')"
        )
        before = connection.execute("SELECT * FROM payment_intents").fetchone()
    provider.initialize()
    with closing(provider.connect()) as connection:
        assert (
            connection.execute(
                "SELECT id,merchant_account_id,payer_account_id,currency,amount_minor,captured_minor,refunded_minor,status,capture_txn_id,created_at FROM payment_intents"
            ).fetchone()
            == before
        )
        connection.execute(
            "INSERT INTO payment_intents(id,merchant_account_id,currency,amount_minor,status) VALUES ('pi_new','mac_legacy','INR',200,'CREATED')"
        )
        assert connection.execute(
            "SELECT created_at FROM payment_intents WHERE id='pi_new'"
        ).fetchone()[0]
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
