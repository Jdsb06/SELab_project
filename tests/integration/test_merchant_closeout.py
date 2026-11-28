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
