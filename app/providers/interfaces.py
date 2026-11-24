"""Ports only. Day 3 implements atomic ledger operations behind these contracts."""

from abc import ABC, abstractmethod
from collections.abc import Iterator
from contextlib import AbstractContextManager
from datetime import datetime
from typing import Any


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
