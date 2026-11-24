from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient
from openapi_spec_validator import validate

from app.main import app


def test_frozen_contract() -> None:
    contract = yaml.safe_load(Path("openapi.yaml").read_text())
    validate(contract)
    assert app.openapi() == contract, "Review the contract and route changes together"
    required = {
        "/v1/wallets",
        "/v1/wallets/{wallet_id}",
        "/v1/transfers",
        "/v1/transactions/{txn_id}",
        "/v1/transactions/{txn_id}/reversal",
        "/v1/admin/reconciliation",
    }
    assert required <= contract["paths"].keys()
    assert "/v1/admin/seeds" not in contract["paths"]


def test_public_wallet_is_only_a_skeleton() -> None:
    with TestClient(app) as client:
        response = client.post("/v1/wallets", json={"currency": "INR"})
    assert response.status_code == 501
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["code"] == "not_implemented"


@pytest.mark.parametrize("amount", [0, -1, 1.5, True, 9223372036854775808])
def test_invalid_amount(amount: object) -> None:
    with TestClient(app) as client:
        response = client.post(
            "/v1/transfers",
            headers={"Idempotency-Key": "test"},
            json={
                "source_account_id": "a",
                "destination_account_id": "b",
                "currency": "INR",
                "amount_minor": amount,
            },
        )
    assert response.status_code == 422


def test_reconciliation_auth_and_empty_stub(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LEDGER_ADMIN_KEY", "test-only")
    with TestClient(app) as client:
        assert client.get("/admin/reconciliation").status_code in (401, 403)
        assert (
            client.get("/admin/reconciliation", headers={"X-Admin-Key": "wrong"}).status_code == 401
        )
        response = client.get("/admin/reconciliation", headers={"X-Admin-Key": "test-only"})
        assert response.status_code == 200
        assert response.json()["stage"] == "design-stub"
        assert response.json()["debit_totals"] == {}
        assert (
            client.get("/v1/admin/reconciliation", headers={"X-Admin-Key": "test-only"}).json()
            == response.json()
        )
