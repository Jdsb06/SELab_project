"""SQLite connection and migration infrastructure; ledger methods are Day 3."""

import hashlib
import re
import sqlite3
from pathlib import Path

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


class SQLiteProvider:
    """Composition root infrastructure; not a fake implementation of the ledger port."""

    def __init__(self, database: str) -> None:
        self.database = database

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database, timeout=5, isolation_level=None)
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("PRAGMA busy_timeout=5000")
        connection.execute("PRAGMA synchronous=FULL")
        return connection

    def initialize(self) -> None:
        connection = self.connect()
        try:
            migrate(connection)
        finally:
            connection.close()
