"""Child process checkpoint for the crash tests. It operates on a test database."""

import sys
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from time import sleep
from typing import NoReturn
from unittest.mock import patch

from app.application.ledger import LedgerService, Transfer
from app.extensions.payments import PaymentService
from app.extensions.webhooks import WebhookService
from app.providers.interfaces import Clock, StoredResponse, WebhookTransport
from app.providers.sqlite import SQLiteProvider
from app.providers.sqlite.ledger import SQLiteLedgerSession


def pause_for_parent(marker: Path, value: str) -> NoReturn:
    pending = marker.with_suffix(".tmp")
    pending.write_text(value)
    pending.replace(marker)
    while True:
        sleep(1)


class CrashReceiver(WebhookTransport):
    def __init__(self, marker: Path) -> None:
        self.marker = marker

    def send(self, url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        pause_for_parent(self.marker, headers["X-Webhook-Id"])


class FixedClock(Clock):
    def __init__(self, time: str) -> None:
        self.time = datetime.fromisoformat(time)

    def now(self) -> datetime:
        return self.time


def complete_then_pause(marker: Path) -> Callable[..., None]:
    original = SQLiteLedgerSession.complete

    def complete(
        session: SQLiteLedgerSession,
        scope: str,
        key: str,
        response: StoredResponse,
        txn_id: str | None,
    ) -> None:
        original(session, scope, key, response, txn_id)
        pause_for_parent(marker, key)

    return complete


def main() -> None:
    operation, database, path, *args = sys.argv[1:]
    provider = SQLiteProvider(database)
    ledger = LedgerService(provider)
    marker = Path(path)
    if operation == "webhook":
        WebhookService(provider, FixedClock(args[0])).run_once(CrashReceiver(marker))
        return
    with patch.object(SQLiteLedgerSession, "complete", complete_then_pause(marker)):
        if operation == "transfer":
            ledger.transfer(Transfer(args[0], args[1], "INR", 10), "pending")
        elif operation == "reversal":
            ledger.reverse(args[0], "pending")
        elif operation == "capture":
            PaymentService(provider).capture(args[0], args[1], "pending")
        else:
            raise ValueError(f"Unknown crash operation {operation!r}")


if __name__ == "__main__":
    main()
