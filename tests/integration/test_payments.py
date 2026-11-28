import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.application.ledger import LedgerError, LedgerService, Transfer
from app.application.reconciliation import reconcile
from app.extensions.merchants import MerchantService
from app.extensions.payments import PaymentService
from app.main import app
from app.providers.interfaces import Clock, StorageError
from app.providers.sqlite import SQLiteProvider

KEY = "mk_" + "p" * 40


class ManualClock(Clock):
    def __init__(self) -> None:
        self.value = datetime(2026, 11, 27, tzinfo=UTC)

    def now(self) -> datetime:
        return self.value


@dataclass
class PaymentSetup:
    provider: SQLiteProvider
    payments: PaymentService
    ledger: LedgerService
    clock: ManualClock
    owner: str
    merchant: str
    payer: str
    receiver: str

    def create(self, key: str = "create", amount: int = 600) -> str:
        response = self.payments.create(self.owner, self.merchant, "INR", amount, key)
        return str(json.loads(response.body)["id"])


@pytest.fixture
def payments(tmp_path: Path) -> PaymentSetup:
    provider = SQLiteProvider(str(tmp_path / "payments.sqlite"))
    provider.initialize()
    clock = ManualClock()
    ledger = LedgerService(provider, clock)
    merchants = MerchantService(provider, clock)
    merchant = merchants.provision("Shop", "INR", KEY)
    payer = ledger.create_wallet("INR").id
    receiver = ledger.create_wallet("INR").id
    ledger.seed(payer, 1000)
    return PaymentSetup(
        provider,
        PaymentService(provider, clock),
        ledger,
        clock,
        merchant["merchant_id"],
        merchant["account_id"],
        payer,
        receiver,
    )


def test_full_lifecycle_and_persistent_replay(payments: PaymentSetup) -> None:
    p = payments
    intent = p.create()
    assert p.create() == intent
    with pytest.raises(LedgerError) as error:
        p.create(amount=601)
    assert error.value.code == "idempotency_conflict"
    authorized = p.payments.confirm(p.owner, intent, p.payer, "confirm")
    assert json.loads(authorized.body)["status"] == "AUTHORIZED"
    assert p.ledger.wallet(p.payer).balance == 1000
    with pytest.raises(LedgerError) as error:
        p.ledger.transfer(Transfer(p.payer, p.receiver, "INR", 401), "too-much")
    assert error.value.code == "insufficient_funds"
    captured = p.payments.capture(p.owner, intent, "capture")
    reopened = PaymentService(SQLiteProvider(p.provider.database), p.clock)
    assert reopened.capture(p.owner, intent, "capture") == captured
    assert reopened.confirm(p.owner, intent, p.payer, "confirm") == authorized
    assert reopened.get(p.owner, intent).status == "CAPTURED"
    assert p.ledger.wallet(p.payer).balance == 400
    with p.provider.read() as session:
        merchant = session.account(p.merchant)
        assert merchant is not None and merchant.balance == 600
    assert json.loads(captured.body)["entries"][0]["amount_minor"] == 600
    assert reconcile(p.provider).status == "ok"


def test_cancellation_expiry_and_reversal_reservations(payments: PaymentSetup) -> None:
    p = payments
    intent = p.create(amount=1000)
    p.payments.confirm(p.owner, intent, p.payer, "confirm")
    with p.provider.read() as session:
        seed = next(post.txn_id for post in session.postings())
    with pytest.raises(LedgerError, match="insufficient funds"):
        p.ledger.reverse(seed, "blocked-reversal")
    cancelled = p.payments.cancel(p.owner, intent, "cancel")
    assert p.payments.cancel(p.owner, intent, "cancel") == cancelled
    assert p.payments.get(p.owner, intent).status == "CANCELLED"
    second = p.create("second", 1000)
    p.payments.confirm(p.owner, second, p.payer, "confirm-second")
    p.clock.value += timedelta(seconds=600)
    assert p.payments.get(p.owner, second).status == "EXPIRED"
    with pytest.raises(LedgerError) as error:
        p.payments.capture(p.owner, second, "expired")
    assert error.value.code == "invalid_state"
    p.ledger.transfer(Transfer(p.payer, p.receiver, "INR", 1000), "released")
    assert reconcile(p.provider).status == "ok"


def test_competing_authorizations_and_core_debits(payments: PaymentSetup) -> None:
    p = payments
    ids = [p.create("first"), p.create("second")]

    def authorize(index: int) -> str:
        try:
            p.payments.confirm(p.owner, ids[index], p.payer, f"confirm-{index}")
            return "ok"
        except LedgerError as error:
            return error.code

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [
            future.result(timeout=10) for future in [pool.submit(authorize, i) for i in range(2)]
        ]
    assert sorted(results) == ["insufficient_funds", "ok"]
    with p.provider.read() as session:
        assert session.reserved(p.payer, p.clock.now().isoformat()) == 600
    p.ledger.transfer(Transfer(p.payer, p.receiver, "INR", 400), "spend-unreserved")
    with pytest.raises(LedgerError):
        p.ledger.transfer(Transfer(p.payer, p.receiver, "INR", 1), "overspend")
    assert reconcile(p.provider).status == "ok"


def test_invalid_transitions_ownership_and_currencies(payments: PaymentSetup) -> None:
    p = payments
    intent = p.create()
    with pytest.raises(LedgerError):
        p.payments.capture(p.owner, intent, "premature")
    with pytest.raises(LedgerError):
        p.payments.get("mer_other", intent)
    with pytest.raises(LedgerError):
        p.payments.get(p.owner, "pi_missing")
    with pytest.raises(LedgerError):
        p.payments.create(p.owner, p.payer, "INR", 10, "wrong-kind")
    with pytest.raises(LedgerError):
        p.payments.create(p.owner, p.merchant, "USD", 10, "wrong-currency")
    with pytest.raises(LedgerError):
        p.payments.confirm(p.owner, intent, p.merchant, "wrong-payer")
    usd = p.ledger.create_wallet("USD").id
    with pytest.raises(LedgerError):
        p.payments.confirm(p.owner, intent, usd, "wrong-payer-currency")
    p.payments.confirm(p.owner, intent, p.payer, "confirm")
    with pytest.raises(LedgerError):
        p.payments.capture(p.owner, intent, "overcapture", 601)
    p.payments.capture(p.owner, intent, "capture", 600)
    with pytest.raises(LedgerError):
        p.payments.capture(p.owner, intent, "double")
    with pytest.raises(LedgerError):
        p.payments.cancel(p.owner, intent, "cancel-captured")


def test_capture_rolls_back_everything(payments: PaymentSetup) -> None:
    p = payments
    intent = p.create()
    p.payments.confirm(p.owner, intent, p.payer, "confirm")
    with p.provider.connect() as connection:
        connection.execute(
            "CREATE TRIGGER fail_capture BEFORE INSERT ON events WHEN NEW.type='CAPTURE' BEGIN SELECT RAISE(ABORT,'injected'); END"
        )
    with pytest.raises(StorageError):
        p.payments.capture(p.owner, intent, "capture")
    assert p.payments.get(p.owner, intent).status == "AUTHORIZED"
    assert p.ledger.wallet(p.payer).balance == 1000
    with p.provider.read() as session:
        assert session.reserved(p.payer, p.clock.now().isoformat()) == 600
    with p.provider.connect() as connection:
        assert (
            connection.execute(
                "SELECT count(*) FROM idempotency_keys WHERE key='capture'"
            ).fetchone()[0]
            == 0
        )
        assert (
            connection.execute("SELECT count(*) FROM transactions WHERE type='CAPTURE'").fetchone()[
                0
            ]
            == 0
        )
        connection.execute("DROP TRIGGER fail_capture")
    p.payments.capture(p.owner, intent, "capture")
    assert reconcile(p.provider).status == "ok"


def test_http_payments_and_disable_preserves_live_holds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("LEDGER_DATABASE", str(tmp_path / "http.sqlite"))
    monkeypatch.setenv("LEDGER_EXTENSIONS", "merchants,payments")
    with TestClient(app) as client:
        merchant = app.state.merchants.provision("Shop", "INR", KEY)
        payer = app.state.ledger.create_wallet("INR").id
        receiver = app.state.ledger.create_wallet("INR").id
        app.state.ledger.seed(payer, 1000)
        headers = {"X-API-Key": KEY, "Idempotency-Key": "http-create"}
        assert client.post("/v1/payment-intents", json={}).status_code == 401
        created = client.post(
            "/v1/payment-intents",
            headers=headers,
            json={
                "merchant_account_id": merchant["account_id"],
                "currency": "INR",
                "amount_minor": 600,
            },
        )
        assert created.status_code == 201
        path = "/v1/payment-intents/" + created.json()["id"]
        headers["Idempotency-Key"] = "http-confirm"
        assert (
            client.post(
                path + "/confirm", headers=headers, json={"payer_account_id": payer}
            ).status_code
            == 201
        )
        assert client.get(path, headers=headers).json()["status"] == "AUTHORIZED"
    monkeypatch.setenv("LEDGER_EXTENSIONS", "")
    with TestClient(app) as client:
        assert client.get(path, headers=headers).status_code == 404
        assert (
            client.post(
                "/v1/transfers",
                headers={"Idempotency-Key": "disabled-spend"},
                json={
                    "source_account_id": payer,
                    "destination_account_id": receiver,
                    "currency": "INR",
                    "amount_minor": 401,
                },
            ).status_code
            == 409
        )
    monkeypatch.setenv("LEDGER_EXTENSIONS", "merchants,payments")
    with TestClient(app) as client:
        headers["Idempotency-Key"] = "http-capture"
        assert client.post(path + "/capture", headers=headers).status_code == 201
        headers["Idempotency-Key"] = "invalid-cancel"
        assert client.post(path + "/cancel", headers=headers).status_code == 409
        assert (
            client.post(
                "/v1/payment-intents",
                headers={**headers, "Idempotency-Key": "bad key"},
                json={
                    "merchant_account_id": merchant["account_id"],
                    "currency": "INR",
                    "amount_minor": 600,
                },
            ).status_code
            == 422
        )


@pytest.mark.parametrize("bps,expected", [(250, 15), (10000, 600), (0, 0)])
def test_capture_posts_fee_in_one_transaction(
    payments: PaymentSetup, bps: int, expected: int
) -> None:
    p = payments
    service = PaymentService(p.provider, p.clock, fee_bps=bps)
    intent = p.create()
    service.confirm(p.owner, intent, p.payer, "confirm")
    result = service.capture(p.owner, intent, "capture")
    assert service.capture(p.owner, intent, "capture") == result
    entries = json.loads(result.body)["entries"]
    assert sum(e["amount_minor"] for e in entries if e["direction"] == "DEBIT") == 600
    assert sum(e["amount_minor"] for e in entries if e["direction"] == "CREDIT") == 600
    record = service.get(p.owner, intent)
    assert record.fee_minor == expected
    with p.provider.read() as session:
        merchant = session.account(p.merchant)
        assert merchant is not None and merchant.balance == 600 - expected
        if expected:
            fee = session.account(record.fee_account_id or "")
            assert fee is not None and fee.balance == expected and fee.currency == "INR"
    assert reconcile(p.provider).status == "ok"


def test_fee_account_and_hold_rollback_on_failure(payments: PaymentSetup) -> None:
    p = payments
    service = PaymentService(p.provider, p.clock, fee_bps=250)
    intent = p.create()
    service.confirm(p.owner, intent, p.payer, "confirm")
    with p.provider.connect() as connection:
        connection.execute(
            "CREATE TRIGGER fail_fee BEFORE INSERT ON events WHEN NEW.type='CAPTURE' BEGIN SELECT RAISE(ABORT,'injected'); END"
        )
    with pytest.raises(StorageError):
        service.capture(p.owner, intent, "capture")
    assert service.get(p.owner, intent).fee_minor == 0
    assert service.get(p.owner, intent).status == "AUTHORIZED"
    with p.provider.read() as session:
        assert not any(account.kind == "PLATFORM_FEE" for account in session.accounts())
    assert reconcile(p.provider).status == "ok"


def test_partial_full_refunds_and_replay(payments: PaymentSetup) -> None:
    p = payments
    intent = p.create()
    p.payments.confirm(p.owner, intent, p.payer, "confirm")
    capture = p.payments.capture(p.owner, intent, "capture")
    first = p.payments.refund(p.owner, intent, 200, "refund-one")
    assert p.payments.refund(p.owner, intent, 200, "refund-one") == first
    assert p.payments.get(p.owner, intent).status == "PARTIALLY_REFUNDED"
    assert p.payments.get(p.owner, intent).refunded_minor == 200
    with pytest.raises(LedgerError) as error:
        p.payments.refund(p.owner, intent, 201, "refund-one")
    assert error.value.code == "idempotency_conflict"
    second = p.payments.refund(p.owner, intent, 400, "refund-two")
    assert p.payments.get(p.owner, intent).status == "REFUNDED"
    assert p.payments.refund(p.owner, intent, 200, "refund-one") == first
    assert p.payments.refund_ids(p.owner, intent) == sorted(
        [json.loads(first.body)["id"], json.loads(second.body)["id"]]
    )
    assert p.ledger.transaction(json.loads(capture.body)["id"])["type"] == "CAPTURE"
    assert p.ledger.wallet(p.payer).balance == 1000
    assert reconcile(p.provider).status == "ok"
    with pytest.raises(LedgerError):
        p.payments.refund(p.owner, intent, 1, "over-refund")


def test_concurrent_refunds_do_not_exceed_capture(payments: PaymentSetup) -> None:
    p = payments
    intent = p.create()
    p.payments.confirm(p.owner, intent, p.payer, "confirm")
    p.payments.capture(p.owner, intent, "capture")

    def refund(key: str) -> str:
        try:
            p.payments.refund(p.owner, intent, 400, key)
            return "ok"
        except LedgerError as error:
            return error.code

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [
            future.result(timeout=10)
            for future in [pool.submit(refund, key) for key in ("refund-a", "refund-b")]
        ]
    assert sorted(results) == ["ok", "refund_limit"]
    assert p.payments.get(p.owner, intent).refunded_minor == 400
    assert len(p.payments.refund_ids(p.owner, intent)) == 1
    assert reconcile(p.provider).status == "ok"


def test_refund_link_failure_rolls_back_and_refunds_are_immutable(payments: PaymentSetup) -> None:
    import sqlite3

    p = payments
    intent = p.create()
    with pytest.raises(LedgerError):
        p.payments.refund(p.owner, intent, 100, "before-capture")
    p.payments.confirm(p.owner, intent, p.payer, "confirm")
    p.payments.capture(p.owner, intent, "capture")
    with pytest.raises(LedgerError):
        p.payments.refund("mer_other", intent, 100, "not-owner")
    with p.provider.connect() as connection:
        connection.execute(
            "CREATE TRIGGER fail_refund BEFORE INSERT ON payment_refunds BEGIN SELECT RAISE(ABORT,'injected'); END"
        )
    with pytest.raises(StorageError):
        p.payments.refund(p.owner, intent, 100, "refund")
    assert p.payments.get(p.owner, intent).refunded_minor == 0
    assert p.ledger.wallet(p.payer).balance == 400
    with p.provider.connect() as connection:
        assert (
            connection.execute("SELECT count(*) FROM transactions WHERE type='REFUND'").fetchone()[
                0
            ]
            == 0
        )
        assert (
            connection.execute(
                "SELECT count(*) FROM idempotency_keys WHERE key='refund'"
            ).fetchone()[0]
            == 0
        )
        connection.execute("DROP TRIGGER fail_refund")
    refunded = p.payments.refund(p.owner, intent, 100, "refund")
    assert (
        PaymentService(SQLiteProvider(p.provider.database), p.clock).refund(
            p.owner, intent, 100, "refund"
        )
        == refunded
    )
    with p.provider.connect() as connection:
        for sql in [
            "DELETE FROM payment_refunds",
            "UPDATE payment_refunds SET intent_id=intent_id",
            "INSERT OR REPLACE INTO payment_refunds SELECT * FROM payment_refunds",
        ]:
            with pytest.raises(sqlite3.IntegrityError, match="immutable"):
                connection.execute(sql)
    assert reconcile(p.provider).status == "ok"


def test_refunds_retain_fees_and_require_gross_funding(payments: PaymentSetup) -> None:
    p = payments
    service = PaymentService(p.provider, p.clock, fee_bps=250)
    intent = p.create()
    service.confirm(p.owner, intent, p.payer, "confirm")
    service.capture(p.owner, intent, "capture")
    with pytest.raises(LedgerError) as error:
        service.refund(p.owner, intent, 600, "gross-refund")
    assert error.value.code == "insufficient_funds"
    assert service.get(p.owner, intent).refunded_minor == 0
    service.refund(p.owner, intent, 585, "net-refund")
    assert service.get(p.owner, intent).refunded_minor == 585
    with p.provider.read() as session:
        fee = session.account(service.get(p.owner, intent).fee_account_id or "")
        assert fee is not None and fee.balance == 15
    assert reconcile(p.provider).status == "ok"


def test_http_refund_auth_validation_and_disabled_modules(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("LEDGER_DATABASE", str(tmp_path / "refund-http.sqlite"))
    monkeypatch.setenv("LEDGER_EXTENSIONS", "merchants,payments,fees,refunds")
    monkeypatch.setenv("LEDGER_PLATFORM_FEE_BPS", "250")
    with TestClient(app) as client:
        merchant = app.state.merchants.provision("Shop", "INR", KEY)
        other_key = "mk_" + "q" * 40
        app.state.merchants.provision("Other", "INR", other_key)
        payer = app.state.ledger.create_wallet("INR").id
        app.state.ledger.seed(payer, 1000)
        owner = merchant["merchant_id"]
        service = app.state.payments
        created = service.create(owner, merchant["account_id"], "INR", 600, "create")
        id = json.loads(created.body)["id"]
        service.confirm(owner, id, payer, "confirm")
        service.capture(owner, id, "capture")
        path = f"/v1/payment-intents/{id}/refunds"
        assert client.post(path, json={"amount_minor": 100}).status_code == 401
        assert (
            client.post(
                path,
                headers={"X-API-Key": other_key, "Idempotency-Key": "cross"},
                json={"amount_minor": 100},
            ).status_code
            == 403
        )
        headers = {"X-API-Key": KEY, "Idempotency-Key": "refund"}
        for amount in (-1, 0, 1.5, True, 2**63):
            assert (
                client.post(path, headers=headers, json={"amount_minor": amount}).status_code == 422
            )
        assert client.post(path, headers=headers, json={"amount_minor": 100}).status_code == 201
        assert len(client.get(path, headers=headers).json()) == 1
        assert client.get("/v1/merchants/mer_missing", headers=headers).status_code == 403
        with pytest.raises(LedgerError):
            app.state.merchants.profile("mer_missing", "mer_missing")
        with pytest.raises(LedgerError):
            service.create(owner, "mac_missing", "INR", 10, "missing")
        with pytest.raises(LedgerError):
            service.confirm(owner, id, payer, "double-confirm")
    monkeypatch.setenv("LEDGER_EXTENSIONS", "")
    with TestClient(app) as client:
        for path in [
            "/v1/payouts",
            "/v1/events",
            "/v1/webhook-endpoints",
            "/v1/admin/fees",
            "/v1/wallets/wal_missing/transactions",
        ]:
            assert client.get(path).status_code == 404
