from contextlib import closing
from pathlib import Path

import pytest

from app.providers.interfaces import DatabaseBusy
from app.providers.sqlite import SQLiteProvider, immediate


def test_immediate_rolls_back_the_whole_unit(tmp_path: Path) -> None:
    provider = SQLiteProvider(str(tmp_path / "rollback.sqlite"))
    provider.initialize()
    with closing(provider.connect()) as connection:
        with pytest.raises(RuntimeError), immediate(connection):
            connection.execute("INSERT INTO users (id,name) VALUES ('user','Example')")
            raise RuntimeError("test rollback")
        assert not connection.in_transaction
        assert connection.execute("SELECT COUNT(*) FROM users").fetchone() == (0,)
        with immediate(connection):
            connection.execute("INSERT INTO users (id,name) VALUES ('user','Example')")
    with closing(provider.connect()) as connection:
        assert connection.execute("SELECT COUNT(*) FROM users").fetchone() == (1,)


def test_busy_deadline_then_safe_retry(tmp_path: Path) -> None:
    provider = SQLiteProvider(str(tmp_path / "busy.sqlite"), busy_timeout_ms=35)
    provider.initialize()
    with closing(provider.connect()) as writer, closing(provider.connect()) as contender:
        with immediate(writer), pytest.raises(DatabaseBusy), immediate(contender):
            pytest.fail("A second writer cannot hold the write reservation")
        assert contender.execute("PRAGMA busy_timeout").fetchone() == (35,)
        assert not contender.in_transaction
        with immediate(contender):
            assert contender.in_transaction


def test_ledger_session_creates_wallet_on_shared_connection(tmp_path: Path) -> None:
    provider = SQLiteProvider(str(tmp_path / "wallet.sqlite"))
    provider.initialize()
    with provider.write() as session:
        assert not session.user_exists("usr_test")
        session.create_user("usr_test", "now")
        session.create_account("wal_test", "usr_test", "INR", "USER_WALLET", "now")
        assert session.user_exists("usr_test")
    with provider.read() as session:
        account = session.account("wal_test")
        assert account is not None and account.balance == 0 and account.currency == "INR"


def test_read_snapshot_stays_read_only_across_a_concurrent_commit(tmp_path: Path) -> None:
    from app.application.ledger import LedgerService
    from app.providers.interfaces import StorageError

    provider = SQLiteProvider(str(tmp_path / "snapshot.sqlite"))
    provider.initialize()
    with provider.read() as snapshot:
        assert snapshot.accounts() == []
        wallet = LedgerService(provider).create_wallet("INR")
        assert snapshot.account(wallet.id) is None
        assert snapshot.accounts() == []
    with provider.read() as later:
        assert later.account(wallet.id) == wallet
    with pytest.raises(StorageError), provider.read() as read_only:
        read_only.create_user("blocked", "now")
