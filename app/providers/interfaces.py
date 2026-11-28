"""Ports only. Day 3 implements atomic ledger operations behind these contracts."""

from abc import ABC, abstractmethod
from collections.abc import Iterator
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Literal, Protocol

from app.domain.ledger import Currency, Direction, Transaction, TransactionKind


class LedgerRepository(ABC):
    @abstractmethod
    def transaction(self) -> AbstractContextManager[None]:
        """BEGIN IMMEDIATE; commit once, rollback on any failure. No nested units."""
        ...

    @abstractmethod
    def account(self, account_id: str) -> dict[str, Any]: ...

    @abstractmethod
    def append(self, transaction: dict[str, Any], entries: list[dict[str, Any]]) -> None:
        """Validate zero sum and currency, append entries and update balances atomically."""
        ...

    @abstractmethod
    def transactions(self, account_id: str) -> Iterator[dict[str, Any]]: ...


class IdempotencyStore(ABC):
    @abstractmethod
    def claim(self, scope: str, key: str, request_hash: str) -> dict[str, Any] | None:
        """Within ledger unit: None means claimed; existing row means replay/conflict."""
        ...

    @abstractmethod
    def complete(
        self, scope: str, key: str, response: dict[str, Any], txn_id: str | None, status_code: int
    ) -> None:
        """Persist exact response and status before ledger unit commits."""
        ...


class Clock(ABC):
    @abstractmethod
    def now(self) -> datetime:
        """UTC aware timestamp."""
        ...


class IdGenerator(ABC):
    @abstractmethod
    def new_id(self) -> str: ...


class EventOutbox(ABC):
    @abstractmethod
    def append(self, event: dict[str, Any]) -> None:
        """Insert inside the ledger unit; never send network requests here."""
        ...

    @abstractmethod
    def pending(self, limit: int) -> list[dict[str, Any]]: ...


class WebhookTransport(ABC):
    @abstractmethod
    def send(self, url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        """Return HTTP status; enforce destination and response size policy."""
        ...


class StorageError(Exception):
    """A ledger operation could not be persisted or read."""


class DatabaseBusy(StorageError):
    """The bounded SQLite lock wait expired."""


AccountKind = Literal["SYSTEM_FUNDING", "USER_WALLET", "MERCHANT", "PLATFORM_FEE", "SETTLEMENT"]


@dataclass(frozen=True, slots=True)
class Account:
    id: str
    user_id: str | None
    currency: Currency
    kind: str
    balance: int
    created_at: str


@dataclass(frozen=True, slots=True)
class StoredResponse:
    body: str
    status_code: int


@dataclass(frozen=True, slots=True)
class KeyRecord:
    request_hash: str
    response: StoredResponse | None


@dataclass(frozen=True, slots=True)
class TransactionRecord:
    transaction: Transaction
    reversed_by: str | None


@dataclass(frozen=True, slots=True)
class Posting:
    txn_id: str
    account_id: str
    currency: Currency
    direction: Direction
    amount_minor: int


@dataclass(frozen=True, slots=True)
class StatementRow:
    id: str
    type: TransactionKind
    created_at: str
    delta_minor: int
    balance_minor: int


class LedgerSession(Protocol):
    """Core operations sharing the same persistence connection."""

    def user_exists(self, user_id: str) -> bool: ...
    def create_user(self, user_id: str, created_at: str) -> None: ...
    def create_account(
        self,
        account_id: str,
        user_id: str | None,
        currency: Currency,
        kind: AccountKind,
        created_at: str,
    ) -> None: ...
    def account(self, account_id: str) -> Account | None: ...
    def has_entries(self, account_id: str) -> bool: ...
    def reserved(self, account_id: str, now: str) -> int: ...
    def transaction(self, txn_id: str) -> TransactionRecord | None: ...
    def has_transaction(self, account_id: str, txn_id: str) -> bool: ...
    def statement(
        self,
        account_id: str,
        start: str | None,
        end: str | None,
        kind: TransactionKind | None,
        after: str | None,
        limit: int,
    ) -> list[StatementRow]: ...
    def accounts(self) -> list[Account]: ...
    def transaction_currencies(self) -> dict[str, Currency]: ...
    def postings(self) -> Iterator[Posting]: ...
    def claim(self, scope: str, key: str, request_hash: str) -> KeyRecord | None: ...
    def complete(
        self, scope: str, key: str, response: StoredResponse, txn_id: str | None
    ) -> None: ...
    def append(self, transaction: Transaction, balances: dict[str, int]) -> None: ...
    def record_event(self, id: str, transaction: Transaction, body: str) -> None: ...


class LedgerProvider(Protocol):
    """The service owns the unit of work and its successful commit boundary."""

    def read(self) -> AbstractContextManager[LedgerSession]: ...
    def write(self) -> AbstractContextManager[LedgerSession]: ...
