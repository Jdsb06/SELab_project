import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.application.ledger import LedgerService
from app.extensions.merchants import MerchantService
from app.extensions.payments import PaymentService
from app.main import app
from app.providers.sqlite import SQLiteProvider

KEY = "mk_" + "p" * 40
OTHER_KEY = "mk_" + "q" * 40


def prepare(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, extensions: str
) -> tuple[dict[str, str], str, str]:
    database = str(tmp_path / "ledger.sqlite")
    monkeypatch.setenv("LEDGER_DATABASE", database)
    monkeypatch.setenv("LEDGER_EXTENSIONS", extensions)
    provider = SQLiteProvider(database)
    provider.initialize()
    merchant = MerchantService(provider).provision("Shop", "INR", KEY)
    MerchantService(provider).provision("Other shop", "INR", OTHER_KEY)
    ledger = LedgerService(provider)
    wallet = ledger.create_wallet("INR")
    ledger.seed(wallet.id, 1000)
    payments = PaymentService(provider)
    account, owner = merchant["account_id"], merchant["merchant_id"]
    intent = json.loads(payments.create(owner, account, "INR", 600, "create").body)["id"]
    payments.confirm(owner, intent, wallet.id, "confirm")
    capture = json.loads(payments.capture(owner, intent, "capture").body)["id"]
    return merchant, capture, wallet.id


def test_merchant_transaction_is_outside_public_lookup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, capture, _ = prepare(tmp_path, monkeypatch, "merchants,payments")
    with TestClient(app) as client:
        path = f"/v1/transactions/{capture}"
        assert client.get(path).status_code == 404
        assert (
            client.post(path + "/reversal", headers={"Idempotency-Key": "public"}).status_code
            == 404
        )
    monkeypatch.setenv("LEDGER_EXTENSIONS", "")
    with TestClient(app) as client:
        assert client.get(f"/v1/transactions/{capture}").status_code == 404


def test_simulated_payout_settles_once_and_is_owner_scoped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    merchant, _, _ = prepare(tmp_path, monkeypatch, "merchants,payments,payouts")
    headers = {"X-API-Key": KEY, "Idempotency-Key": "payout"}
    body = {"merchant_account_id": merchant["account_id"], "currency": "INR", "amount_minor": 200}
    with TestClient(app) as client:
        response = client.post("/v1/payouts", headers=headers, json=body)
        assert response.status_code == 201
        payout = response.json()
        assert payout["status"] == "SETTLED"
        assert payout["transaction"]["type"] == "PAYOUT"
        assert client.post("/v1/payouts", headers=headers, json=body).content == response.content
        assert (
            client.post(
                "/v1/payouts", headers=headers, json={**body, "amount_minor": 201}
            ).status_code
            == 409
        )
        for invalid_body, code in [
            ({**body, "currency": "USD"}, 422),
            ({**body, "amount_minor": 401}, 409),
        ]:
            assert (
                client.post(
                    "/v1/payouts",
                    headers={**headers, "Idempotency-Key": "rejected"},
                    json=invalid_body,
                ).status_code
                == code
            )
        path = f"/v1/payouts/{payout['id']}"
        assert client.get(path, headers={"X-API-Key": OTHER_KEY}).status_code == 404
        assert client.get(f"/v1/transactions/{payout['id']}").status_code == 404
    with TestClient(app) as client:
        assert client.get(path, headers=headers).json() == payout
        profile = client.get(f"/v1/merchants/{merchant['merchant_id']}", headers=headers)
        assert profile.json()["accounts"][0]["balance"] == 400


def test_account_statements_filter_and_keep_exact_running_balances(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    merchant, capture, wallet = prepare(tmp_path, monkeypatch, "merchants,payments,payouts,history")
    monkeypatch.setenv("LEDGER_ADMIN_KEY", "test-admin-key")
    headers = {"X-API-Key": KEY, "Idempotency-Key": "statement-payout"}
    merchant_path = f"/v1/merchant-accounts/{merchant['account_id']}/statement"
    wallet_path = f"/v1/wallets/{wallet}/transactions"
    with TestClient(app) as client:
        payout = client.post(
            "/v1/payouts",
            headers=headers,
            json={
                "merchant_account_id": merchant["account_id"],
                "currency": "INR",
                "amount_minor": 150,
            },
        ).json()
        first = client.get(merchant_path, headers=headers, params={"limit": 1}).json()
        assert first["currency"] == "INR"
        assert first["items"][0]["id"] == capture
        assert first["items"][0]["balance_minor"] == 600
        cursor = first["next_cursor"]
        assert cursor
        second = client.get(merchant_path, headers=headers, params={"cursor": cursor}).json()
        assert second["items"] == [
            {
                "id": payout["id"],
                "type": "PAYOUT",
                "created_at": payout["transaction"]["created_at"],
                "delta_minor": -150,
                "balance_minor": 450,
            }
        ]
        assert second["next_cursor"] is None
        assert client.get(merchant_path, headers={"X-API-Key": OTHER_KEY}).status_code == 404
        assert (
            client.get(merchant_path, headers=headers, params={"cursor": "invalid"}).status_code
            == 422
        )
        assert (
            client.get(
                merchant_path, headers=headers, params={"cursor": cursor, "kind": "PAYOUT"}
            ).status_code
            == 422
        )
        assert (
            client.get(merchant_path, headers=headers, params={"kind": "PAYOUT"}).json()["items"]
            == second["items"]
        )
        assert (
            client.get(
                merchant_path, headers=headers, params={"through_date": "2000-01-01"}
            ).json()["items"]
            == []
        )
        assert (
            client.get(
                merchant_path,
                headers=headers,
                params={"from_date": "2020-01-02", "through_date": "2020-01-01"},
            ).status_code
            == 422
        )
        assert client.get(wallet_path).status_code in (401, 403)
        wallet_history = client.get(wallet_path, headers={"X-Admin-Key": "test-admin-key"}).json()
        assert [entry["balance_minor"] for entry in wallet_history["items"]] == [1000, 400]


def test_extension_request_limits_and_logs_leave_core_and_financial_state_intact(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    merchant, _, _ = prepare(tmp_path, monkeypatch, "merchants,payments,payouts,observability")
    monkeypatch.setenv("LEDGER_EXTENSION_REQUESTS_PER_MINUTE", "1")
    caplog.set_level("INFO", logger="ledger.extensions")
    headers = {"X-API-Key": KEY, "Idempotency-Key": "must-not-log"}
    with TestClient(app) as client:
        profile = client.get(f"/v1/merchants/{merchant['merchant_id']}", headers=headers)
        assert profile.status_code == 200
        blocked = client.post(
            "/v1/payouts",
            headers=headers,
            json={
                "merchant_account_id": merchant["account_id"],
                "currency": "INR",
                "amount_minor": 10,
            },
        )
        assert blocked.status_code == 429
        assert 1 <= int(blocked.headers["Retry-After"]) <= 60
        assert blocked.json()["code"] == "rate_limited"
        assert blocked.headers["X-Request-ID"] == blocked.json()["request_id"]
        assert client.get("/health").status_code == 200
        provider = SQLiteProvider(str(tmp_path / "ledger.sqlite"))
        with provider.read() as session:
            balance = session.account(merchant["account_id"])
            assert balance is not None and balance.balance == 600
    records = [
        json.loads(record.message)
        for record in caplog.records
        if record.name == "ledger.extensions"
    ]
    assert [item["status"] for item in records] == [200, 429]
    assert records[1]["feature"] == "payouts"
    assert records[1]["request_id"] == blocked.headers["X-Request-ID"]
    assert KEY not in caplog.text
    assert "must-not-log" not in caplog.text
    assert merchant["account_id"] not in caplog.text
