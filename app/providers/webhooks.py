"""Persistence contracts for webhook subscriptions and delivery attempts."""

from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import Protocol

from app.providers.interfaces import LedgerSession


@dataclass(frozen=True, slots=True)
class WebhookEvent:
    id: str
    type: str
    txn_id: str | None
    created_at: str


@dataclass(frozen=True, slots=True)
class Delivery:
    id: str
    event_id: str
    endpoint_id: str
    status: str
    attempts: int
    cycle: int
    next_attempt_at: str
    last_status: int | None


@dataclass(frozen=True, slots=True)
class DeliveryAttempt:
    cycle: int
    attempt: int
    started_at: str
    finished_at: str | None
    result: str
    http_status: int | None


@dataclass(frozen=True, slots=True)
class DeliveryWork:
    delivery: Delivery
    endpoint_url: str
    secret_ref: str
    raw_body: str


class WebhookSession(LedgerSession, Protocol):
    def add_endpoint(self, id: str, owner: str, url: str, secret_ref: str, now: str) -> None: ...
    def disable_endpoint(self, id: str, owner: str) -> bool: ...
    def webhook_events(self, owner: str, after: str | None, limit: int) -> list[WebhookEvent]: ...
    def deliveries(self, owner: str, limit: int) -> list[Delivery]: ...
    def delivery(self, owner: str, id: str) -> Delivery | None: ...
    def delivery_attempts(self, id: str) -> list[DeliveryAttempt]: ...
    def replay_delivery(self, id: str, now: str) -> bool: ...
    def claim_delivery(self, now: str, lease_until: str) -> DeliveryWork | None: ...
    def finish_delivery(
        self,
        work: DeliveryWork,
        now: str,
        status: str,
        next_attempt_at: str,
        http_status: int | None,
    ) -> None: ...


class WebhookProvider(Protocol):
    def read(self) -> AbstractContextManager[WebhookSession]: ...
    def write(self) -> AbstractContextManager[WebhookSession]: ...
