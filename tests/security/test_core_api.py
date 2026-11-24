from contextlib import closing
from pathlib import Path
from sqlite3 import connect

import pytest
from fastapi.testclient import TestClient


def transfer_input() -> dict[str, object]:
    return dict(
        source_account_id="wal_source",
        destination_account_id="wal_target",
        currency="INR",
        amount_minor=1,
    )


@pytest.mark.parametrize("amount", [0, -1, 1.5, True, "1.0", "1", 2**63, 10**120])
def test_money_inputs_are_strict(ledger_http: tuple[TestClient, Path], amount: object) -> None:
    client, _ = ledger_http
    response = client.post(
        "/v1/transfers",
        json={**transfer_input(), "amount_minor": amount},
        headers={"Idempotency-Key": "key"},
    )
    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["request_id"] == response.headers["X-Request-ID"]
    assert str(amount) not in response.json()["detail"]


@pytest.mark.parametrize("headers", [{}, {"Idempotency-Key": " "}, {"Idempotency-Key": "a" * 256}])
def test_missing_blank_or_oversized_key(
    ledger_http: tuple[TestClient, Path], headers: dict[str, str]
) -> None:
    client, _ = ledger_http
    assert client.post("/v1/transfers", json=transfer_input(), headers=headers).status_code == 422


def test_malformed_or_unknown_inputs(ledger_http: tuple[TestClient, Path]) -> None:
    client, database = ledger_http
    key = {"Idempotency-Key": "one"}
    assert client.post("/v1/wallets", json={"currency": "EUR"}).status_code == 422
    assert (
        client.post("/v1/wallets", json={"currency": "INR", "user_id": "absent"}).status_code == 404
    )
    assert client.get("/v1/wallets/wal.bad").status_code == 422
    assert client.get("/v1/wallets/wal_absent").status_code == 404
    for field, value in (("source_account_id", "a'b"), ("unexpected", None)):
        response = client.post(
            "/v1/transfers", json={**transfer_input(), field: value}, headers=key
        )
        assert response.status_code == 422
        assert "a'b" not in response.text
    wrong = client.post(
        "/v1/transfers", content="{}", headers={**key, "Content-Type": "text/plain"}
    )
    assert wrong.status_code == 400
    broken_json = client.post(
        "/v1/transfers", content="{", headers={**key, "Content-Type": "application/json"}
    )
    assert broken_json.status_code == 400
    with closing(connect(database)) as connection:
        assert connection.execute("SELECT COUNT(*) FROM idempotency_keys").fetchone() == (0,)


def test_business_errors_do_not_consume_key(ledger_http: tuple[TestClient, Path]) -> None:
    client, database = ledger_http
    accounts = [
        client.post("/v1/wallets", json={"currency": c}).json()["id"] for c in ("INR", "INR", "USD")
    ]
    key = {"Idempotency-Key": "reuse-after-failure"}
    for target, status, code in (
        (accounts[0], 422, "validation_error"),
        (accounts[2], 422, "currency_mismatch"),
        (accounts[1], 409, "insufficient_funds"),
        ("absent", 404, "not_found"),
    ):
        payload = {
            **transfer_input(),
            "source_account_id": accounts[0],
            "destination_account_id": target,
        }
        response = client.post("/v1/transfers", json=payload, headers=key)
        assert response.status_code == status and response.json()["code"] == code
    with closing(connect(database)) as connection:
        assert connection.execute("SELECT COUNT(*) FROM idempotency_keys").fetchone() == (0,)
