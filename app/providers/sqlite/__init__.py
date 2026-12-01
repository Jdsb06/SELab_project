"""SQLite connection, migration, and unit-of-work infrastructure."""

import hashlib
import re
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path
from time import monotonic_ns

from app.providers.interfaces import DatabaseBusy, StorageError
from app.providers.sqlite.ledger import SQLiteLedgerSession

MIGRATIONS = Path(__file__).with_name("migrations")


def migrate(connection: sqlite3.Connection, directory: Path = MIGRATIONS) -> None:
    """Apply a numbered migration batch atomically, including migration metadata.

    SQL files contain statements, not BEGIN/COMMIT or PRAGMA. executescript is
    deliberately avoided: it implicitly commits and breaks rollback guarantees.
    Recheck metadata after acquiring the writer lock to serialize startup races.
    """
    if connection.in_transaction:
        raise ValueError("migration requires an idle connection")
    files = sorted(directory.glob("*.sql"))
    if not directory.is_dir() or not files:
        raise ValueError("no SQL migrations found")
    versions = [p.name.split("_", 1)[0] for p in files]
    if any(not re.fullmatch(r"[0-9]{4}_[a-z0-9_]+\.sql", p.name) for p in files):
        raise ValueError("expected NNNN_name.sql")
    if len(set(versions)) != len(versions):
        raise ValueError("duplicate migration version")
    connection.execute("PRAGMA foreign_keys=ON")
    connection.execute("BEGIN IMMEDIATE")
    try:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations "
            "(version TEXT PRIMARY KEY, checksum TEXT NOT NULL, "
            "applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )
        applied = dict(connection.execute("SELECT version, checksum FROM schema_migrations"))
        if set(applied) - set(versions):
            raise ValueError("database contains unknown migrations")
        for version, path in zip(versions, files, strict=True):
            sql = path.read_text(encoding="utf-8")
            checksum = hashlib.sha256(sql.encode()).hexdigest()
            if version in applied:
                if applied[version] != checksum:
                    raise ValueError("applied migration was modified")
                continue
            if applied and version < max(applied):
                raise ValueError("out-of-order migration")
            statement = ""
            for line in sql.splitlines(keepends=True):
                statement += line
                if sqlite3.complete_statement(statement):
                    if re.match(
                        r"\s*(BEGIN|COMMIT|END|ROLLBACK|PRAGMA|VACUUM|ATTACH|DETACH)\b",
                        re.sub(r"/\*.*?\*/|--[^\n]*", "", statement, flags=re.S),
                        re.I,
                    ):
                        raise ValueError("migration must not control the connection")
                    connection.execute(statement)
                    statement = ""
            if statement.strip():
                raise ValueError("incomplete SQL statement")
            connection.execute(
                "INSERT INTO schema_migrations(version,checksum) VALUES (?,?)", (version, checksum)
            )
        connection.commit()
    except BaseException:
        connection.rollback()
        raise


def _is_busy(error: sqlite3.Error) -> bool:
    return (getattr(error, "sqlite_errorcode", 0) & 255) == sqlite3.SQLITE_BUSY


@contextmanager
def immediate(connection: sqlite3.Connection) -> Iterator[None]:
    """Retry only lock acquisition within one total busy-timeout budget."""
    (timeout_ms,) = connection.execute("PRAGMA busy_timeout").fetchone()
    deadline_ns = monotonic_ns() + timeout_ms * 1_000_000
    try:
        for attempts_left in (3, 2, 1):
            remaining_ms = max(0, (deadline_ns - monotonic_ns()) // 1_000_000)
            connection.execute(f"PRAGMA busy_timeout={remaining_ms // attempts_left}")
            try:
                connection.execute("BEGIN IMMEDIATE")
                break
            except sqlite3.OperationalError as error:
                if not _is_busy(error):
                    raise
                if attempts_left == 1 or monotonic_ns() >= deadline_ns:
                    raise DatabaseBusy("SQLite writer lock remained busy") from error
    finally:
        connection.execute(f"PRAGMA busy_timeout={timeout_ms}")
    try:
        yield
        connection.commit()
    except BaseException:
        connection.rollback()
        raise


_RUNTIME_SQL = frozenset(
    {
        sqlite3.SQLITE_SELECT,
        sqlite3.SQLITE_READ,
        sqlite3.SQLITE_INSERT,
        sqlite3.SQLITE_UPDATE,
        sqlite3.SQLITE_DELETE,
        sqlite3.SQLITE_FUNCTION,
        sqlite3.SQLITE_TRANSACTION,
        sqlite3.SQLITE_RECURSIVE,
    }
)


def _authorize_runtime_sql(
    action: int, name: str | None, value: str | None, database: str | None, source: str | None
) -> int:
    if action == sqlite3.SQLITE_PRAGMA:
        if name in {"busy_timeout", "foreign_key_check", "integrity_check"} or (
            name == "query_only" and value in (None, "ON")
        ):
            return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY
    if action in _RUNTIME_SQL:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


class SQLiteProvider:
    def __init__(
        self, database: str, *, busy_timeout_ms: int = 5000, deliver_webhooks: bool = False
    ) -> None:
        self.database = database
        self.busy_timeout_ms = busy_timeout_ms
        self.deliver_webhooks = deliver_webhooks

    def connect(self, *, read_only: bool = False) -> sqlite3.Connection:
        if read_only and self.database != ":memory:":
            return sqlite3.connect(
                f"{Path(self.database).resolve().as_uri()}?mode=ro",
                uri=True,
                timeout=self.busy_timeout_ms / 1000,
                isolation_level=None,
            )
        connection = sqlite3.connect(
            self.database, timeout=self.busy_timeout_ms / 1000, isolation_level=None
        )
        try:
            connection.execute("PRAGMA foreign_keys=ON")
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute("PRAGMA synchronous=FULL")
        except BaseException:
            connection.close()
            raise
        return connection

    def initialize(self) -> None:
        with closing(self.connect()) as connection:
            migrate(connection)

    @contextmanager
    def _connection(self, *, read_only: bool = False) -> Iterator[sqlite3.Connection]:
        try:
            with closing(self.connect(read_only=read_only)) as connection:
                connection.execute("PRAGMA recursive_triggers=ON")
                connection.set_authorizer(_authorize_runtime_sql)
                yield connection
        except sqlite3.Error as error:
            if _is_busy(error):
                raise DatabaseBusy("SQLite writer lock remained busy") from error
            raise StorageError("SQLite operation failed") from error

    @contextmanager
    def read(self) -> Iterator[SQLiteLedgerSession]:
        with self._connection(read_only=True) as connection:
            connection.execute("PRAGMA query_only=ON")
            connection.execute("BEGIN")
            try:
                yield SQLiteLedgerSession(connection, deliver_webhooks=self.deliver_webhooks)
            finally:
                connection.rollback()

    @contextmanager
    def write(self) -> Iterator[SQLiteLedgerSession]:
        with self._connection() as connection, immediate(connection):
            yield SQLiteLedgerSession(connection, deliver_webhooks=self.deliver_webhooks)
