import hashlib
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.application.ledger import LedgerError
from app.extensions.config import ExtensionConfig
from app.extensions.merchants import MerchantService
from app.main import app
from app.merchant_cli import main
from app.providers.sqlite import SQLiteProvider

KEY = "mk_" + "a" * 40
OTHER_KEY = "mk_" + "b" * 40


@pytest.fixture
def merchants(tmp_path: Path) -> MerchantService:
    provider = SQLiteProvider(str(tmp_path / "merchants.sqlite"))
    provider.initialize()
    return MerchantService(provider)


def test_provision_authenticate_rotate_revoke(merchants: MerchantService) -> None:
    result = merchants.provision("Shop", "INR", KEY)
    owner = result["merchant_id"]
    assert merchants.authenticate(KEY) == owner
    assert merchants.profile(owner, owner)["accounts"][0]["balance"] == 0
    with merchants.provider.read() as session:
        account = session.account(result["account_id"])
        assert account is not None and account.kind == "MERCHANT"
    assert isinstance(merchants.provider, SQLiteProvider)
    with merchants.provider.connect() as connection:
        persisted = connection.execute("SELECT key_hash FROM api_keys").fetchone()[0]
        assert persisted == hashlib.sha256(KEY.encode()).hexdigest()
    metadata = merchants.credentials(owner)
    assert KEY not in repr(metadata) and persisted not in repr(metadata)
    replacement = merchants.rotate(owner, result["key_id"], OTHER_KEY)
    assert replacement.merchant_id == owner
    with pytest.raises(LedgerError, match="Invalid merchant key"):
        merchants.authenticate(KEY)
    assert merchants.authenticate(OTHER_KEY) == owner
    merchants.revoke(replacement.id)
    merchants.revoke(replacement.id)
    with pytest.raises(LedgerError, match="Invalid merchant key"):
        merchants.authenticate(OTHER_KEY)


def test_isolation_and_atomic_rotation(merchants: MerchantService) -> None:
    first = merchants.provision("First", "INR", KEY)
    second = merchants.provision("Second", "USD", OTHER_KEY)
    with pytest.raises(LedgerError) as error:
        merchants.profile(first["merchant_id"], second["merchant_id"])
    assert error.value.code == "forbidden"
    with pytest.raises(LedgerError):
        merchants.rotate(second["merchant_id"], first["key_id"], "mk_" + "c" * 40)
    with pytest.raises(LedgerError):
        merchants.rotate(first["merchant_id"], first["key_id"], OTHER_KEY)
    assert merchants.authenticate(KEY) == first["merchant_id"]
    assert merchants.authenticate(OTHER_KEY) == second["merchant_id"]
    with pytest.raises(LedgerError):
        merchants.credentials("mer_missing")
    with pytest.raises(LedgerError):
        merchants.revoke("key_missing")


@pytest.mark.parametrize("key", ["", "short", "mk_" + "!" * 40, "x" * 200])
def test_invalid_key(merchants: MerchantService, key: str) -> None:
    with pytest.raises(LedgerError):
        merchants.provision("Shop", "INR", key)
    with pytest.raises(LedgerError):
        merchants.authenticate(key)


@pytest.mark.parametrize("name,currency", [("", "INR"), ("x" * 201, "INR"), ("Shop", "EUR")])
def test_invalid_merchant(merchants: MerchantService, name: str, currency: str) -> None:
    with pytest.raises(LedgerError):
        merchants.provision(name, currency, KEY)  # type: ignore[arg-type]


def test_http_metadata_auth_and_flag(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    database = tmp_path / "http.sqlite"
    monkeypatch.setenv("LEDGER_DATABASE", str(database))
    monkeypatch.setenv("LEDGER_EXTENSIONS", "merchants")
    monkeypatch.setenv("LEDGER_ADMIN_KEY", "test-admin")
    with TestClient(app) as client:
        service = app.state.merchants
        result = service.provision("Shop", "INR", KEY)
        path = "/v1/merchants/" + result["merchant_id"]
        assert client.get(path).status_code == 401
        assert client.get(path, headers={"X-API-Key": "invalid"}).status_code == 401
        response = client.get(path, headers={"X-API-Key": KEY})
        assert response.status_code == 200 and KEY not in response.text
        assert client.get("/v1/admin/api-keys").status_code == 401
        assert client.get("/v1/admin/api-keys", headers={"X-Admin-Key": "wrong"}).status_code == 401
        listing = client.get(
            "/v1/admin/api-keys",
            params={"merchant_id": result["merchant_id"]},
            headers={"X-Admin-Key": "test-admin"},
        )
        assert listing.status_code == 200 and "key_hash" not in listing.text
        assert "key" not in listing.json()[0]
        assert (
            client.post("/v1/admin/api-keys", headers={"X-Admin-Key": "test-admin"}).status_code
            == 405
        )
        assert (
            client.delete(
                "/v1/admin/api-keys/" + result["key_id"], headers={"X-Admin-Key": "test-admin"}
            ).status_code
            == 204
        )
        assert client.get(path, headers={"X-API-Key": KEY}).status_code == 401
    monkeypatch.setenv("LEDGER_EXTENSIONS", "")
    with TestClient(app) as client:
        assert client.get(path, headers={"X-API-Key": KEY}).status_code == 404
        assert client.get("/v1/admin/api-keys").status_code == 404
        assert client.post("/v1/payment-intents").status_code == 404
        assert client.post("/v1/wallets", json={"currency": "INR"}).status_code == 201


@pytest.mark.parametrize("value", ["unknown", "payments", "merchants,fees", "merchants,refunds"])
def test_config_fails_closed(value: str) -> None:
    with pytest.raises(ValueError):
        ExtensionConfig.parse(value)


def test_cli_secrets_and_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    database = tmp_path / "cli.sqlite"
    SQLiteProvider(str(database)).initialize()
    monkeypatch.setenv("LEDGER_DATABASE", str(database))
    monkeypatch.setenv("LEDGER_EXTENSIONS", "merchants")
    monkeypatch.setenv("LEDGER_MERCHANT_KEY", KEY)
    assert main(["provision", "--name", "Local shop", "--currency", "INR"]) == 0
    output = capsys.readouterr()
    assert KEY not in output.out + output.err
    result = json.loads(output.out)
    arguments = ["--merchant", result["merchant_id"], "--key-id", result["key_id"]]
    monkeypatch.setenv("LEDGER_MERCHANT_KEY", OTHER_KEY)
    assert main(["rotate", *arguments]) == 0
    replacement = json.loads(capsys.readouterr().out)
    assert main(["revoke", "--merchant", result["merchant_id"], "--key-id", replacement["id"]]) == 0
    assert main(["rotate", "--merchant", "bad!", "--key-id", "bad!"]) == 1
    monkeypatch.delenv("LEDGER_MERCHANT_KEY")
    assert main(["provision", "--name", "Missing secret", "--currency", "INR"]) == 1
    monkeypatch.setenv("LEDGER_EXTENSIONS", "")
    assert main(["revoke", *arguments]) == 1
    monkeypatch.setenv("LEDGER_EXTENSIONS", "merchants")
    monkeypatch.setenv("LEDGER_DATABASE", str(tmp_path / "absent.sqlite"))
    assert main(["provision", "--name", "Missing database", "--currency", "INR"]) == 1
