"""Merchant persistence ports and metadata; secrets never cross response ports."""

from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import Any, Protocol, TypedDict

from app.domain.ledger import Currency
from app.providers.interfaces import Account, LedgerSession


@dataclass(frozen=True)
class Credential:
    id: str
    merchant_id: str
    revoked_at: str | None
    created_at: str


class MerchantProfile(TypedDict):
    id: str
    name: str
    accounts: list[dict[str, Any]]


@dataclass(frozen=True)
class PaymentRecord:
    id: str
    merchant_account_id: str
    payer_account_id: str | None
    currency: Currency
    amount_minor: int
    captured_minor: int
    refunded_minor: int
    status: str
    capture_txn_id: str | None
    created_at: str
    expires_at: str | None
    fee_minor: int
    fee_account_id: str | None


class MerchantSession(LedgerSession, Protocol):
    def add_refund(self, intent_id: str, txn_id: str) -> None: ...
    def refund_ids(self, intent_id: str) -> list[str]: ...
    def intent(self, id: str) -> PaymentRecord | None: ...
    def create_intent(self, intent: PaymentRecord) -> None: ...
    def save_intent(self, intent: PaymentRecord) -> None: ...
    def create_merchant(self, id: str, name: str, created_at: str) -> None: ...
    def merchant_name(self, id: str) -> str | None: ...
    def merchant_accounts(self, id: str) -> list[Account]: ...
    def credential_owner(self, key_hash: str) -> str | None: ...
    def credential(self, id: str) -> Credential | None: ...
    def credentials(self, merchant_id: str) -> list[Credential]: ...
    def key_exists(self, key_hash: str) -> bool: ...
    def add_credential(self, id: str, merchant_id: str, key_hash: str, now: str) -> None: ...
    def revoke_credential(self, id: str, now: str) -> None: ...


class MerchantProvider(Protocol):
    def read(self) -> AbstractContextManager[MerchantSession]: ...
    def write(self) -> AbstractContextManager[MerchantSession]: ...
