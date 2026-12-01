import json
import signal
import sqlite3
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import UTC, datetime, timedelta
from functools import partial
from pathlib import Path
from subprocess import Popen
from sys import executable
from time import monotonic, sleep
from typing import Any

import pytest

from app.application.ledger import LedgerService, Transfer
from app.application.reconciliation import reconcile
from app.extensions.merchants import MerchantService
from app.extensions.payments import PaymentService
from app.extensions.webhooks import WebhookService
from app.providers.interfaces import (
    Clock,
    DatabaseBusy,
    StorageError,
    WebhookTransport,
)
from app.providers.sqlite import SQLiteProvider, immediate


def dump(provider: SQLiteProvider) -> tuple[str, ...]:
    with closing(provider.connect(read_only=True)) as connection:
        return tuple(connection.iterdump())


def wait_for_checkpoint(process: Popen[bytes], path: Path) -> str:
    deadline = monotonic() + 10
    while not path.exists():
        assert process.poll() is None, "Child exited before the checkpoint"
        assert monotonic() < deadline, "Child did not reach the pre-commit checkpoint"
        sleep(0.01)
    value = path.read_text()
    process.kill()
    assert process.wait(timeout=5) == -signal.SIGKILL
    return value


def run_child(phase: str, provider: SQLiteProvider, marker: Path, *args: str) -> Popen[bytes]:
    return Popen(
        [
            executable,
            str(Path(__file__).with_name("day7_recovery_child.py")),
            phase,
            provider.database,
            str(marker),
            *args,
        ]
    )


class TestClock(Clock):
    __test__ = False

    def __init__(self, time: datetime) -> None:
        self.time = time

    def now(self) -> datetime:
        return self.time


@pytest.mark.parametrize("operation", ["transfer", "reversal", "capture"])
def test_sigkill_before_commit_preserves_previous_state(tmp_path: Path, operation: str) -> None:
    provider = SQLiteProvider(str(tmp_path / "crash.sqlite"))
    provider.initialize()
    ledger = LedgerService(provider)
    source, target = [ledger.create_wallet("INR").id for _ in range(2)]
    ledger.seed(source, 100)
    transfer = Transfer(source, target, "INR", 10)
    existing = ledger.transfer(transfer, "existing")
    existing_id = json.loads(existing.body)["id"]
    payments = PaymentService(provider)
    args: tuple[str, ...]
    if operation == "capture":
        merchant = MerchantService(provider).provision("Crash merchant", "INR", "mk_" + "c" * 40)
        owner = merchant["merchant_id"]
        intent = json.loads(
            payments.create(owner, merchant["account_id"], "INR", 20, "create").body
        )["id"]
        payments.confirm(owner, intent, source, "authorize")
        args = (owner, intent)
        invoke = partial(payments.capture, owner, intent, "pending")
    elif operation == "reversal":
        args = (existing_id,)
        invoke = partial(ledger.reverse, existing_id, "pending")
    else:
        args = (source, target)
        invoke = partial(ledger.transfer, transfer, "pending")

    before = dump(provider)
    marker = tmp_path / "checkpoint"
    with run_child(operation, provider, marker, *args) as process:
        try:
            wait_for_checkpoint(process, marker)
        finally:
            if process.poll() is None:
                process.kill()
    reopened = SQLiteProvider(provider.database)
    reopened.initialize()
    assert dump(reopened) == before
    assert LedgerService(reopened).transfer(transfer, "existing") == existing
    assert dump(reopened) == before
    result = invoke()
    after = dump(reopened)
    assert result.status_code == 201
    assert invoke() == result
    assert dump(reopened) == after
    assert reconcile(reopened).status == "ok"
    with closing(reopened.connect(read_only=True)) as connection:
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


class RecordingReceiver(WebhookTransport):
    def __init__(self) -> None:
        self.ids: list[str] = []

    def send(self, url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        self.ids.append(headers["X-Webhook-Id"])
        return 202


def test_sigkill_during_delivery_reclaims_lease_with_same_event(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    provider = SQLiteProvider(str(tmp_path / "webhook.sqlite"), deliver_webhooks=True)
    provider.initialize()
    ledger = LedgerService(provider)
    payer = ledger.create_wallet("INR").id
    ledger.seed(payer, 50)
    merchant = MerchantService(provider).provision("Webhook receiver", "INR", "mk_" + "w" * 40)
    owner, account = merchant["merchant_id"], merchant["account_id"]
    monkeypatch.setenv(f"LEDGER_WEBHOOK_SECRET_{owner.upper()}", "test-fixture-" * 4)
    WebhookService(provider).register(owner, "https://receiver.example/events", "register")
    payments = PaymentService(provider)
    intent = json.loads(payments.create(owner, account, "INR", 50, "create").body)["id"]
    payments.confirm(owner, intent, payer, "confirm")
    capture = payments.capture(owner, intent, "capture")
    now = datetime.now(UTC) + timedelta(seconds=1)
    marker = tmp_path / "delivery-checkpoint"
    with run_child("webhook", provider, marker, now.isoformat()) as process:
        try:
            accepted_event = wait_for_checkpoint(process, marker)
        finally:
            if process.poll() is None:
                process.kill()

    reopened = SQLiteProvider(provider.database)
    clock = TestClock(now - timedelta(hours=1))
    worker = WebhookService(reopened, clock)
    receiver = RecordingReceiver()
    [lease] = worker.deliveries(owner, 10)
    assert lease.status == "IN_FLIGHT"
    assert lease.event_id == accepted_event
    assert not worker.run_once(receiver)
    clock.time = now + timedelta(seconds=11)
    assert worker.run_once(receiver)
    assert not worker.run_once(receiver)
    assert receiver.ids == [accepted_event]
    detail = worker.detail(owner, lease.id)
    assert detail["status"] == "DELIVERED"
    attempt_log = detail["attempt_log"]
    assert isinstance(attempt_log, list)
    assert [item["result"] for item in attempt_log] == ["DELIVERED", "LEASE_EXPIRED"]
    assert PaymentService(reopened).capture(owner, intent, "capture") == capture
    report = reconcile(reopened)
    assert report.status == "ok" and report.transaction_count == 2


class FaultConnection(sqlite3.Connection):
    """Raise at a specified DML boundary while retaining the real SQLite transaction."""

    writes: int = 0
    write_index: int
    position: str
    code: int

    def trip(self) -> None:
        error = sqlite3.OperationalError("Injected storage error")
        error.sqlite_errorcode = self.code
        raise error

    def execute(self, sql: str, parameters: Any = (), /) -> sqlite3.Cursor:
        if sql.split(maxsplit=1)[0].upper() not in {"INSERT", "UPDATE", "DELETE"}:
            return super().execute(sql, parameters)
        self.writes += 1
        target = self.writes == self.write_index
        if target and self.position == "before":
            self.trip()
        result = super().execute(sql, parameters)
        if target and self.position == "after":
            self.trip()
        return result

    def executemany(self, sql: str, parameters: Iterable[Any], /) -> sqlite3.Cursor:
        result = self.cursor()
        for row in parameters:
            result = self.execute(sql, row)
        return result


@pytest.mark.parametrize("write_index", range(1, 9))
@pytest.mark.parametrize("position", ["before", "after"])
@pytest.mark.parametrize("code", [sqlite3.SQLITE_FULL, sqlite3.SQLITE_READONLY])
def test_transfer_rolls_back_at_each_sql_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, write_index: int, position: str, code: int
) -> None:
    provider = SQLiteProvider(str(tmp_path / "failure.sqlite"))
    provider.initialize()
    ledger = LedgerService(provider)
    source, target = [ledger.create_wallet("INR").id for _ in range(2)]
    ledger.seed(source, 25)
    before = dump(provider)
    raw_connect = sqlite3.connect
    connections: list[FaultConnection] = []

    def connect(database: str, **kwargs: Any) -> FaultConnection:
        result = raw_connect(database, factory=FaultConnection, **kwargs)
        result.write_index, result.position, result.code = write_index, position, code
        connections.append(result)
        return result

    payload = Transfer(source, target, "INR", 10)
    with monkeypatch.context() as patch:
        patch.setattr(sqlite3, "connect", connect)
        with pytest.raises(StorageError, match="SQLite operation failed"):
            ledger.transfer(payload, "fault-key")
    assert [connection.writes for connection in connections] == [write_index]
    assert dump(provider) == before
    expected = ledger.transfer(payload, "fault-key")
    assert ledger.transfer(payload, "fault-key") == expected
    assert reconcile(provider).status == "ok"


def test_busy_storm_leaves_all_keys_retryable(tmp_path: Path) -> None:
    provider = SQLiteProvider(str(tmp_path / "busy.sqlite"), busy_timeout_ms=30)
    provider.initialize()
    ledger = LedgerService(provider)
    source, target = [ledger.create_wallet("INR").id for _ in range(2)]
    ledger.seed(source, 20)
    payload = Transfer(source, target, "INR", 1)
    keys = [f"busy-{index}" for index in range(8)]
    before = dump(provider)

    def rejected(key: str) -> None:
        with pytest.raises(DatabaseBusy):
            ledger.transfer(payload, key)

    with closing(provider.connect()) as writer, immediate(writer):
        with ThreadPoolExecutor(max_workers=len(keys)) as workers:
            assert list(workers.map(rejected, keys, timeout=5)) == [None] * len(keys)
    assert dump(provider) == before
    assert all(ledger.transfer(payload, key).status_code == 201 for key in keys)
    assert ledger.wallet(target).balance == len(keys)
    assert reconcile(provider).status == "ok"
