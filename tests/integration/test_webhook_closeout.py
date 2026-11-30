import hashlib
import hmac
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.application.ledger import LedgerService
from app.extensions.merchants import MerchantService
from app.extensions.payments import PaymentService
from app.extensions.webhooks import WebhookService
from app.main import app
from app.providers.interfaces import Clock, WebhookTransport
from app.providers.sqlite import SQLiteProvider


class Receiver(WebhookTransport):
    def __init__(self) -> None:
        self.received: list[tuple[bytes, dict[str, str]]] = []
        self.result = 202

    def send(self, url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        assert url == "https://receiver.example/events"
        assert timeout == 3
        self.received.append((body, headers))
        return self.result


def receiver_accepts_signature(
    body: bytes, headers: dict[str, str], secret: str, received_at: int
) -> bool:
    """Apply the documented signature and freshness checks in the test receiver."""
    timestamp = headers["X-Webhook-Timestamp"]
    if abs(received_at - int(timestamp)) > 300:
        return False
    digest = hmac.new(secret.encode(), timestamp.encode() + b"." + body, hashlib.sha256)
    return hmac.compare_digest(headers["X-Webhook-Signature"], "v1=" + digest.hexdigest())


class FixedClock(Clock):
    def __init__(self) -> None:
        self.value = datetime.now(UTC) + timedelta(seconds=1)

    def now(self) -> datetime:
        return self.value


def test_delivery_signature_replay_and_owner_scope(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    database = str(tmp_path / "ledger.sqlite")
    monkeypatch.setenv("LEDGER_DATABASE", database)
    monkeypatch.setenv("LEDGER_EXTENSIONS", "merchants,payments,payouts,webhooks")
    provider = SQLiteProvider(database)
    provider.initialize()
    key = "mk_" + "a" * 40
    other_key = "mk_" + "b" * 40
    merchant = MerchantService(provider).provision("Shop", "INR", key)
    MerchantService(provider).provision("Other", "INR", other_key)
    account, owner = merchant["account_id"], merchant["merchant_id"]
    secret = "test-webhook-signing-material-32"
    monkeypatch.setenv(f"LEDGER_WEBHOOK_SECRET_{owner.upper()}", secret)
    ledger = LedgerService(provider)
    wallet = ledger.create_wallet("INR")
    ledger.seed(wallet.id, 1000)
    payments = PaymentService(provider)
    intent = json.loads(payments.create(owner, account, "INR", 600, "create").body)["id"]
    payments.confirm(owner, intent, wallet.id, "confirm")
    payments.capture(owner, intent, "capture")

    headers = {"X-API-Key": key, "Idempotency-Key": "register"}
    receiver = Receiver()
    with TestClient(app) as client:
        response = client.post(
            "/v1/webhook-endpoints",
            headers=headers,
            json={"url": "https://receiver.example/events"},
        )
        assert response.status_code == 201
        assert (
            client.post(
                "/v1/webhook-endpoints",
                headers=headers,
                json={"url": "https://receiver.example/events"},
            ).content
            == response.content
        )
        assert secret not in response.text
        rejected = client.post(
            "/v1/webhook-endpoints",
            headers={**headers, "Idempotency-Key": "local"},
            json={"url": "https://127.0.0.1/events"},
        )
        assert rejected.status_code == 422
        created = client.post(
            "/v1/payouts",
            headers={**headers, "Idempotency-Key": "pay"},
            json={"merchant_account_id": account, "currency": "INR", "amount_minor": 100},
        )
        assert created.status_code == 201
        listing = client.get("/v1/webhook-deliveries", headers=headers).json()
        assert len(listing) == 1 and listing[0]["status"] == "PENDING"
        path = f"/v1/webhook-deliveries/{listing[0]['id']}"
        assert client.get(path, headers={"X-API-Key": other_key}).status_code == 404
        assert client.get("/v1/webhook-deliveries", headers={"X-API-Key": other_key}).json() == []
        assert secret not in client.get(path, headers=headers).text
        assert client.get("/v1/events", headers=headers).json()["items"]
        assert not client.get("/v1/events", headers={"X-API-Key": other_key}).json()["items"]
        assert app.state.webhooks.run_once(receiver)
        delivered = client.get(path, headers=headers).json()
        assert delivered["status"] == "DELIVERED"
        assert delivered["attempt_log"][0]["result"] == "DELIVERED"
        body, signed = receiver.received[0]
        timestamp = int(signed["X-Webhook-Timestamp"])
        assert receiver_accepts_signature(body, signed, secret, int(datetime.now(UTC).timestamp()))
        for offset in (-300, 0, 300):
            assert receiver_accepts_signature(body, signed, secret, timestamp + offset)
        for offset in (-301, 301):
            assert not receiver_accepts_signature(body, signed, secret, timestamp + offset)
        assert not receiver_accepts_signature(body + b" ", signed, secret, timestamp)
        changed_timestamp = {**signed, "X-Webhook-Timestamp": str(timestamp + 1)}
        assert not receiver_accepts_signature(body, changed_timestamp, secret, timestamp)
        assert signed["X-Webhook-Id"] == listing[0]["event_id"]
        replay_headers = {**headers, "Idempotency-Key": "replay"}
        replay = client.post(path + "/replay", headers=replay_headers)
        assert replay.status_code == 202
        assert client.post(path + "/replay", headers=replay_headers).content == replay.content
        assert app.state.webhooks.run_once(receiver)
        final = client.get(path, headers=headers).json()
        assert [entry["cycle"] for entry in final["attempt_log"]] == [2, 1]
        assert receiver.received[0][0] == receiver.received[1][0]
        clock = FixedClock()
        worker = WebhookService(provider, clock)
        receiver.result = 429
        assert (
            client.post(
                path + "/replay", headers={**headers, "Idempotency-Key": "failure-cycle"}
            ).status_code
            == 202
        )
        for index, wait in enumerate((1, 2, 4, 8, 16, 1), start=1):
            assert worker.run_once(receiver)
            assert client.get(path, headers=headers).json()["attempts"] == index
            assert not worker.run_once(receiver)
            clock.value += timedelta(seconds=wait)
        dead = client.get(path, headers=headers).json()
        assert dead["status"] == "DEAD" and dead["last_status"] == 429
        assert [entry["result"] for entry in dead["attempt_log"][:6]] == [
            "DEAD",
            "RETRY",
            "RETRY",
            "RETRY",
            "RETRY",
            "RETRY",
        ]
        assert all(
            headers["X-Webhook-Id"] == listing[0]["event_id"] for _, headers in receiver.received
        )
        endpoint = response.json()["id"]
        disable_headers = {**headers, "Idempotency-Key": "disable"}
        assert (
            client.delete(f"/v1/webhook-endpoints/{endpoint}", headers=disable_headers).status_code
            == 204
        )
        assert (
            client.delete(f"/v1/webhook-endpoints/{endpoint}", headers=disable_headers).status_code
            == 204
        )
        assert (
            client.post(
                path + "/replay", headers={**headers, "Idempotency-Key": "disabled-replay"}
            ).status_code
            == 409
        )
