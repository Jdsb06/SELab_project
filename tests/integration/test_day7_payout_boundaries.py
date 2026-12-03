from pathlib import Path

import pytest

from app.application.ledger import LedgerError
from app.extensions.merchants import MerchantService
from app.extensions.payouts import PayoutService
from app.providers.interfaces import StorageError
from app.providers.sqlite import SQLiteProvider


def test_payout_missing_resources_and_invalid_settlement_setup(tmp_path: Path) -> None:
    provider = SQLiteProvider(str(tmp_path / "payout.sqlite"))
    provider.initialize()
    merchant = MerchantService(provider).provision("Payout test", "INR", "mk_" + "z" * 40)
    service = PayoutService(provider)
    owner = merchant["merchant_id"]
    with pytest.raises(LedgerError) as missing:
        service.create(owner, "wal_missing", "INR", 1, "payout-test")
    assert missing.value.code == "not_found"
    with pytest.raises(LedgerError) as absent:
        service.get(owner, "txn_missing")
    assert absent.value.code == "not_found"
    with provider.write() as session:
        session.create_account(
            "settlement_inr", None, "INR", "PLATFORM_FEE", "2026-11-30T00:00:00+00:00"
        )
    with pytest.raises(StorageError, match="Invalid settlement account"):
        service.create(owner, merchant["account_id"], "INR", 1, "payout-test")
    with provider.read() as session:
        assert not session.transaction_currencies()
        assert list(session.postings()) == []
