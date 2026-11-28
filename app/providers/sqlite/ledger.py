"""Parameterized SQLite persistence within a single caller-owned unit of work."""

import sqlite3
from collections.abc import Iterator
from typing import cast

from app.domain.ledger import Currency, Direction, Entry, Money, Transaction, TransactionKind
from app.providers.interfaces import (
    Account,
    AccountKind,
    KeyRecord,
    Posting,
    StatementRow,
    StorageError,
    StoredResponse,
    TransactionRecord,
)
from app.providers.sqlite.merchants import SQLiteMerchantSession
from app.providers.sqlite.webhooks import SQLiteWebhookSession


class SQLiteLedgerSession(SQLiteMerchantSession, SQLiteWebhookSession):
    def __init__(self, connection: sqlite3.Connection, *, deliver_webhooks: bool = False) -> None:
        self.connection = connection
        self.deliver_webhooks = deliver_webhooks

    def user_exists(self, user_id: str) -> bool:
        return (
            self.connection.execute("SELECT 1 FROM users WHERE id=?", (user_id,)).fetchone()
            is not None
        )

    def create_user(self, user_id: str, created_at: str) -> None:
        self.connection.execute(
            "INSERT INTO users (id,name,created_at) VALUES (?,'Wallet user',?)",
            (user_id, created_at),
        )

    def create_account(
        self,
        account_id: str,
        user_id: str | None,
        currency: Currency,
        kind: AccountKind,
        created_at: str,
    ) -> None:
        self.connection.execute(
            "INSERT INTO accounts (id,user_id,currency,kind,created_at) VALUES (?,?,?,?,?)",
            (account_id, user_id, currency, kind, created_at),
        )

    def account(self, account_id: str) -> Account | None:
        row = self.connection.execute(
            "SELECT id,user_id,currency,kind,balance,created_at FROM accounts WHERE id=?",
            (account_id,),
        ).fetchone()
        if row is None:
            return None
        return Account(*cast(tuple[str, str | None, Currency, str, int, str], row))

    def has_entries(self, account_id: str) -> bool:
        return (
            self.connection.execute(
                "SELECT 1 FROM entries WHERE account_id=? LIMIT 1", (account_id,)
            ).fetchone()
            is not None
        )

    def transaction(self, txn_id: str) -> TransactionRecord | None:
        header = self.connection.execute(
            "SELECT t.type,t.currency,t.created_at,t.seed_account_id,t.reversal_of,r.id "
            "FROM transactions t LEFT JOIN transactions r ON r.reversal_of=t.id WHERE t.id=?",
            (txn_id,),
        ).fetchone()
        if header is None:
            return None
        kind, currency, created, seed_id, reversal_of, reversed_by = cast(
            tuple[TransactionKind, Currency, str, str | None, str | None, str | None], header
        )
        rows = self.connection.execute(
            "SELECT id,account_id,direction,currency,amount_minor "
            "FROM entries WHERE txn_id=? ORDER BY rowid",
            (txn_id,),
        )
        try:
            entries = tuple(
                Entry(id, account, direction, Money(amount, entry_currency))
                for id, account, direction, entry_currency, amount in cast(
                    list[tuple[str, str, Direction, Currency, int]], rows.fetchall()
                )
            )
            transaction = Transaction(
                txn_id, kind, currency, entries, created, seed_id, reversal_of
            )
        except (ValueError, OverflowError) as error:
            raise StorageError("Invalid committed transaction") from error
        return TransactionRecord(transaction, reversed_by)

    def has_transaction(self, account_id: str, txn_id: str) -> bool:
        return (
            self.connection.execute(
                "SELECT 1 FROM entries WHERE account_id=? AND txn_id=?",
                (account_id, txn_id),
            ).fetchone()
            is not None
        )

    def statement(
        self,
        account_id: str,
        start: str | None,
        end: str | None,
        kind: TransactionKind | None,
        after: str | None,
        limit: int,
    ) -> list[StatementRow]:
        rows = self.connection.execute(
            """
            WITH changes AS (
                SELECT t.rowid AS booking, t.id, t.type, t.created_at,
                       SUM(CASE e.direction WHEN 'CREDIT' THEN e.amount_minor
                           ELSE -e.amount_minor END) AS delta
                FROM entries e JOIN transactions t ON t.id=e.txn_id
                WHERE e.account_id=?
                GROUP BY t.rowid
            ), balances AS (
                SELECT *, SUM(delta) OVER (ORDER BY booking ROWS UNBOUNDED PRECEDING) AS balance
                FROM changes
            )
            SELECT id, type, created_at, delta, balance
            FROM balances
            WHERE booking > COALESCE((SELECT rowid FROM transactions WHERE id=?), 0)
              AND (? IS NULL OR substr(created_at, 1, 10) >= ?)
              AND (? IS NULL OR substr(created_at, 1, 10) <= ?)
              AND (? IS NULL OR type = ?)
            ORDER BY booking
            LIMIT ?
            """,
            (account_id, after, start, start, end, end, kind, kind, limit),
        )
        return [
            StatementRow(*row)
            for row in cast(Iterator[tuple[str, TransactionKind, str, int, int]], rows)
        ]

    def accounts(self) -> list[Account]:
        return [
            Account(*cast(tuple[str, str | None, Currency, str, int, str], row))
            for row in self.connection.execute(
                "SELECT id,user_id,currency,kind,balance,created_at FROM accounts ORDER BY id"
            )
        ]

    def transaction_currencies(self) -> dict[str, Currency]:
        rows = self.connection.execute("SELECT id,currency FROM transactions ORDER BY id")
        return dict(cast(Iterator[tuple[str, Currency]], rows))

    def postings(self) -> Iterator[Posting]:
        rows = self.connection.execute(
            "SELECT txn_id,account_id,currency,direction,amount_minor FROM entries"
        )
        for row in cast(Iterator[tuple[str, str, Currency, Direction, int]], rows):
            yield Posting(*row)

    def claim(self, scope: str, key: str, request_hash: str) -> KeyRecord | None:
        row = self.connection.execute(
            "SELECT request_hash,response_json,status_code FROM idempotency_keys "
            "WHERE scope=? AND key=?",
            (scope, key),
        ).fetchone()
        if row is not None:
            fingerprint, body, status = cast(tuple[str, str | None, int | None], row)
            response = (
                StoredResponse(body, status) if body is not None and status is not None else None
            )
            return KeyRecord(fingerprint, response)
        self.connection.execute(
            "INSERT INTO idempotency_keys (scope,key,request_hash,status) VALUES (?,?,?,'IN_FLIGHT')",
            (scope, key, request_hash),
        )
        return None

    def complete(self, scope: str, key: str, response: StoredResponse, txn_id: str | None) -> None:
        self.connection.execute(
            "UPDATE idempotency_keys SET status='COMPLETED',response_json=?,status_code=?,txn_id=? "
            "WHERE scope=? AND key=?",
            (response.body, response.status_code, txn_id, scope, key),
        )

    def append(self, transaction: Transaction, balances: dict[str, int]) -> None:
        self.connection.execute(
            "INSERT INTO transactions (id,type,currency,seed_account_id,reversal_of,created_at) VALUES (?,?,?,?,?,?)",
            (
                transaction.id,
                transaction.kind,
                transaction.currency,
                transaction.seed_account_id,
                transaction.reversal_of,
                transaction.created_at,
            ),
        )
        self.connection.executemany(
            "INSERT INTO entries (id,txn_id,account_id,currency,direction,amount_minor) "
            "VALUES (?,?,?,?,?,?)",
            (
                (
                    entry.id,
                    transaction.id,
                    entry.account_id,
                    entry.money.currency,
                    entry.direction,
                    entry.money.amount_minor,
                )
                for entry in transaction.entries
            ),
        )
        self.connection.executemany(
            "UPDATE accounts SET balance=? WHERE id=?",
            ((balance, id) for id, balance in balances.items()),
        )

    def record_event(self, id: str, transaction: Transaction, body: str) -> None:
        self.connection.execute(
            "INSERT INTO events (id,txn_id,type,payload_json,created_at) VALUES (?,?,?,?,?)",
            (id, transaction.id, transaction.kind, body, transaction.created_at),
        )
        if self.deliver_webhooks:
            self.enqueue_event(id, transaction.id, transaction.created_at)
