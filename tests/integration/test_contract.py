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


def test_audit_and_reconciliation_contract() -> None:
    schema = app.openapi()
    paths = schema["paths"]
    lookup = paths["/v1/transactions/{txn_id}"]["get"]
    reversal = paths["/v1/transactions/{txn_id}/reversal"]["post"]
    transaction_fields = schema["components"]["schemas"]["Transaction"]["properties"]
    assert {"entries", "reversal_of", "reversed_by"} <= transaction_fields.keys()
    for operation, success in ((lookup, "200"), (reversal, "201")):
        assert operation["responses"][success]["content"]["application/json"]["schema"] == {
            "$ref": "#/components/schemas/Transaction"
        }
    assert any(
        param["name"] == "Idempotency-Key" and param["in"] == "header" and param["required"]
        for param in reversal["parameters"]
    )

    assert schema["components"]["securitySchemes"]["AdminKey"] == {
        "type": "apiKey",
        "in": "header",
        "name": "X-Admin-Key",
    }
    for path in ("/v1/admin/reconciliation", "/admin/reconciliation"):
        operation = paths[path]["get"]
        assert operation["security"] == [{"AdminKey": []}]
        assert operation["responses"]["200"]["content"]["application/json"]["schema"] == {
            "$ref": "#/components/schemas/Reconciliation"
        }
        for error in ("401", "500"):
            assert "application/problem+json" in operation["responses"][error]["content"]


def test_public_wallet_returns_zero_balance(ledger_http: tuple[TestClient, Path]) -> None:
    client, _ = ledger_http
    response = client.post("/v1/wallets", json={"currency": "INR"})
    assert response.status_code == 201
    assert response.json()["balance"] == 0


@pytest.mark.parametrize("amount", [0, -1, 1.5, True, 9223372036854775808])
def test_invalid_amount(ledger_http: tuple[TestClient, Path], amount: object) -> None:
    client, _ = ledger_http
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


def test_reconciliation_auth_and_empty_ledger(
    ledger_http: tuple[TestClient, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("LEDGER_ADMIN_KEY", "test-only")
    client, _ = ledger_http
    assert client.get("/admin/reconciliation").status_code in (401, 403)
    assert client.get("/admin/reconciliation", headers={"X-Admin-Key": "wrong"}).status_code == 401
    response = client.get("/admin/reconciliation", headers={"X-Admin-Key": "test-only"})
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["account_count"] == 0
    assert response.json()["debit_totals"] == {}
    assert (
        client.get("/v1/admin/reconciliation", headers={"X-Admin-Key": "test-only"}).json()
        == response.json()
    )
