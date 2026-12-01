import logging
import secrets
from pathlib import Path

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.api.auth import require_admin
from app.extensions.merchants import MerchantService
from app.main import app
from app.providers.sqlite import SQLiteProvider


def test_admin_authentication_uses_constant_time_primitive(monkeypatch: pytest.MonkeyPatch) -> None:
    checked: list[tuple[bytes, bytes]] = []
    compare = secrets.compare_digest

    def record(candidate: bytes, expected: bytes) -> bool:
        checked.append((candidate, expected))
        return compare(candidate, expected)

    monkeypatch.setenv("LEDGER_ADMIN_KEY", "admin-test-fixture")
    monkeypatch.setattr(secrets, "compare_digest", record)
    require_admin("admin-test-fixture")
    with pytest.raises(HTTPException) as error:
        require_admin("other-test-fixture")
    assert error.value.status_code == 401
    assert checked == [
        (b"admin-test-fixture", b"admin-test-fixture"),
        (b"other-test-fixture", b"admin-test-fixture"),
    ]


def test_logs_exclude_credential_and_merchant_information(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    database = str(tmp_path / "redaction.sqlite")
    monkeypatch.setenv("LEDGER_DATABASE", database)
    monkeypatch.setenv("LEDGER_EXTENSIONS", "merchants,observability")
    provider = SQLiteProvider(database)
    provider.initialize()
    api_key = "mk_" + "l" * 40
    operator_name = "synthetic-operator@example.invalid"
    trace_key = "synthetic-ledger-test-trace"
    merchant = MerchantService(provider).provision(operator_name, "INR", api_key)
    caplog.set_level(logging.INFO, logger="ledger.extensions")
    with TestClient(app) as client:
        path = f"/v1/merchants/{merchant['merchant_id']}"
        accepted = client.get(path, headers={"X-API-Key": api_key, "Idempotency-Key": trace_key})
        rejected = client.get(path, headers={"X-API-Key": "invalid-fixture"})
    assert accepted.status_code == 200 and rejected.status_code == 401
    records = [record for record in caplog.records if record.name == "ledger.extensions"]
    assert len(records) == 2
    material = repr([record.__dict__ for record in records])
    for private in (api_key, operator_name, trace_key, "invalid-fixture", merchant["merchant_id"]):
        assert private not in material
    assert api_key not in accepted.text and api_key not in rejected.text
