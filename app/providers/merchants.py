"""Merchant persistence ports and metadata; secrets never cross response ports."""

from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import Any, Protocol, TypedDict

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


class MerchantSession(LedgerSession, Protocol):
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
