from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.application.ledger import LedgerService
from app.domain.ledger import INT64_MAX, Currency
from app.providers.sqlite import SQLiteProvider


@pytest.mark.parametrize(
    "token,status,code",
    [
        ("1e3", 422, "validation_error"),
        ('"100"', 422, "validation_error"),
        ("100.0", 422, "validation_error"),
        ("-0", 422, "validation_error"),
        ("NaN", 422, "validation_error"),
        (str(INT64_MAX + 1), 422, "validation_error"),
        ("9" * 200, 422, "validation_error"),
        ("9" * 5000, 400, "invalid_request"),
        ("001", 400, "invalid_request"),
    ],
    ids=[
        "exponent",
        "string",
        "decimal",
        "negative-zero",
        "nan",
        "int64-overflow",
        "huge-integer",
        "parse-limit",
        "leading-zero",
    ],
)
def test_raw_json_minor_units_and_retry(
    ledger_http: tuple[TestClient, Path], token: str, status: int, code: str
) -> None:
    client, database = ledger_http
    ledger = LedgerService(SQLiteProvider(str(database)))
    source, target = [ledger.create_wallet("INR") for _ in range(2)]
    ledger.seed(source.id, 250)
    payload = (
        f'{{"source_account_id":"{source.id}","destination_account_id":"{target.id}",'
        f'"currency":"INR","amount_minor":{token}}}'
    )
    headers = {"Idempotency-Key": "raw-json-test", "Content-Type": "application/json"}
    failed = client.post("/v1/transfers", headers=headers, content=payload)
    assert failed.status_code == status and failed.json()["code"] == code
    assert ledger.wallet(source.id).balance == 250
    assert ledger.wallet(target.id).balance == 0
    assert (
        client.post(
            "/v1/transfers",
            headers=headers,
            json={
                "source_account_id": source.id,
                "destination_account_id": target.id,
                "currency": "INR",
                "amount_minor": 100,
            },
        ).status_code
        == 201
    )


@pytest.mark.parametrize("currency", ["INR", "USD"])
def test_maximum_transfer_leaves_exact_balance_after_restart(
    ledger_http: tuple[TestClient, Path], currency: Currency
) -> None:
    client, database = ledger_http
    ledger = LedgerService(SQLiteProvider(str(database)))
    source, target = [ledger.create_wallet(currency) for _ in range(2)]
    ledger.seed(source.id, INT64_MAX)
    payload = {
        "source_account_id": source.id,
        "destination_account_id": target.id,
        "currency": currency,
        "amount_minor": INT64_MAX,
    }
    response = client.post("/v1/transfers", headers={"Idempotency-Key": "max"}, json=payload)
    assert response.status_code == 201
    assert [entry["amount_minor"] for entry in response.json()["entries"]] == [INT64_MAX] * 2
    restarted = LedgerService(SQLiteProvider(str(database)))
    assert restarted.wallet(source.id).balance == 0
    assert restarted.wallet(target.id).balance == INT64_MAX
