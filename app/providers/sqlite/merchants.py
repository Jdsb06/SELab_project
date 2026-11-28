"""Merchant adapter sharing the ledger connection and transaction."""

import sqlite3
from typing import cast

from app.domain.ledger import Currency
from app.providers.interfaces import Account
from app.providers.merchants import Credential


class SQLiteMerchantSession:
    connection: sqlite3.Connection

    def create_merchant(self, id: str, name: str, created_at: str) -> None:
        self.connection.execute(
            "INSERT INTO users(id,name,created_at) VALUES (?,?,?)", (id, name, created_at)
        )

    def merchant_name(self, id: str) -> str | None:
        row = self.connection.execute(
            "SELECT name FROM users WHERE id=? AND EXISTS (SELECT 1 FROM accounts WHERE user_id=users.id AND kind='MERCHANT')",
            (id,),
        ).fetchone()
        return cast(str, row[0]) if row else None

    def merchant_accounts(self, id: str) -> list[Account]:
        rows = self.connection.execute(
            "SELECT id,user_id,currency,kind,balance,created_at FROM accounts WHERE user_id=? AND kind='MERCHANT' ORDER BY id",
            (id,),
        )
        return [
            Account(*cast(tuple[str, str | None, Currency, str, int, str], row)) for row in rows
        ]

    def credential_owner(self, key_hash: str) -> str | None:
        row = self.connection.execute(
            "SELECT user_id FROM api_keys WHERE key_hash=? AND role='MERCHANT' AND revoked_at IS NULL",
            (key_hash,),
        ).fetchone()
        return cast(str, row[0]) if row else None

    def credential(self, id: str) -> Credential | None:
        row = self.connection.execute(
            "SELECT id,user_id,revoked_at,created_at FROM api_keys WHERE id=? AND role='MERCHANT'",
            (id,),
        ).fetchone()
        return Credential(*row) if row else None

    def credentials(self, merchant_id: str) -> list[Credential]:
        rows = self.connection.execute(
            "SELECT id,user_id,revoked_at,created_at FROM api_keys WHERE user_id=? AND role='MERCHANT' ORDER BY id",
            (merchant_id,),
        )
        return [Credential(*row) for row in rows]

    def key_exists(self, key_hash: str) -> bool:
        return (
            self.connection.execute(
                "SELECT 1 FROM api_keys WHERE key_hash=?", (key_hash,)
            ).fetchone()
            is not None
        )

    def add_credential(self, id: str, merchant_id: str, key_hash: str, now: str) -> None:
        self.connection.execute(
            "INSERT INTO api_keys(id,user_id,role,key_hash,created_at) VALUES (?,?,'MERCHANT',?,?)",
            (id, merchant_id, key_hash, now),
        )

    def revoke_credential(self, id: str, now: str) -> None:
        self.connection.execute(
            "UPDATE api_keys SET revoked_at=COALESCE(revoked_at,?) WHERE id=?", (now, id)
        )
