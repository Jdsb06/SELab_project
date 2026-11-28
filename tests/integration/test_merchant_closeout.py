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
        assert client.get(f"/v1/transactions/{capture}").status_code == 404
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
