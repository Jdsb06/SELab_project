"""Merchant adapter sharing the ledger connection and transaction."""

import sqlite3
from dataclasses import astuple
from typing import cast

from app.domain.ledger import Currency
from app.providers.interfaces import Account
from app.providers.merchants import Credential, PaymentRecord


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

    def intent(self, id: str) -> PaymentRecord | None:
        row = self.connection.execute(
            "SELECT id,merchant_account_id,payer_account_id,currency,amount_minor,captured_minor,refunded_minor,status,capture_txn_id,created_at,expires_at,fee_minor,fee_account_id FROM payment_intents WHERE id=?",
            (id,),
        ).fetchone()
        return PaymentRecord(*row) if row else None

    def create_intent(self, intent: PaymentRecord) -> None:
        self.connection.execute(
            "INSERT INTO payment_intents(id,merchant_account_id,payer_account_id,currency,amount_minor,captured_minor,refunded_minor,status,capture_txn_id,created_at,expires_at,fee_minor,fee_account_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            astuple(intent),
        )

    def save_intent(self, intent: PaymentRecord) -> None:
        self.connection.execute(
            "UPDATE payment_intents SET payer_account_id=?,captured_minor=?,refunded_minor=?,status=?,capture_txn_id=?,expires_at=?,fee_minor=?,fee_account_id=? WHERE id=?",
            (
                intent.payer_account_id,
                intent.captured_minor,
                intent.refunded_minor,
                intent.status,
                intent.capture_txn_id,
                intent.expires_at,
                intent.fee_minor,
                intent.fee_account_id,
                intent.id,
            ),
        )

    def reserved(self, account_id: str, now: str) -> int:
        rows = self.connection.execute(
            "SELECT amount_minor FROM payment_intents WHERE payer_account_id=? AND status='AUTHORIZED' AND expires_at>?",
            (account_id, now),
        )
        return sum(cast(int, row[0]) for row in rows)

    def add_refund(self, intent_id: str, txn_id: str) -> None:
        self.connection.execute(
            "INSERT INTO payment_refunds(intent_id,txn_id) VALUES (?,?)", (intent_id, txn_id)
        )

    def refund_ids(self, intent_id: str) -> list[str]:
        return [
            cast(str, row[0])
            for row in self.connection.execute(
                "SELECT txn_id FROM payment_refunds WHERE intent_id=? ORDER BY txn_id", (intent_id,)
            )
        ]
