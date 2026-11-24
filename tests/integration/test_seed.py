import json
from contextlib import closing
from pathlib import Path
from sqlite3 import connect

import pytest

from app.application.ledger import LedgerService
from app.cli import main
from app.providers.sqlite import SQLiteProvider


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[LedgerService, str, Path]:
    database = tmp_path / "demo.sqlite"
    provider = SQLiteProvider(str(database))
    provider.initialize()
    ledger = LedgerService(provider)
    monkeypatch.setenv("LEDGER_DATABASE", str(database))
    monkeypatch.setenv("ALLOW_SEEDING", "true")
    monkeypatch.setenv("LEDGER_ENV", "demo")
    return ledger, ledger.create_wallet("USD").id, database


def test_seed_and_refuse_previously_used_empty_wallet(
    demo: tuple[LedgerService, str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    from app.application.ledger import Transfer

    ledger, wallet, _ = demo
    args = ["seed", "--wallet", wallet, "--amount", "100"]
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["type"] == "SEED"
    target = ledger.create_wallet("USD").id
    ledger.transfer(Transfer(wallet, target, "USD", 100), "drain")
    assert ledger.wallet(wallet).balance == 0
    assert main(args) == 1
    assert "unused wallet" in capsys.readouterr().err
    assert ledger.wallet(wallet).balance == 0


@pytest.mark.parametrize(
    "setting,value",
    [("ALLOW_SEEDING", "false"), ("LEDGER_ENV", "production"), ("LEDGER_DATABASE", "")],
)
def test_seed_requires_explicit_demo_settings(
    demo: tuple[LedgerService, str, Path],
    monkeypatch: pytest.MonkeyPatch,
    setting: str,
    value: str,
) -> None:
    ledger, wallet, _ = demo
    monkeypatch.setenv(setting, value)
    assert main(["seed", "--wallet", wallet, "--amount", "1"]) == 1
    assert ledger.wallet(wallet).balance == 0


def test_seed_rejects_outside_demo_path_and_invalid_arguments(
    demo: tuple[LedgerService, str, Path], monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    ledger, wallet, _ = demo
    for id, amount in ((wallet, "0"), (wallet, str(2**63)), ("wal.invalid", "1"), ("missing", "1")):
        assert main(["seed", "--wallet", id, "--amount", amount]) == 1
    monkeypatch.setattr("app.cli.gettempdir", lambda: str(tmp_path / "only-demo"))
    assert main(["seed", "--wallet", wallet, "--amount", "1"]) == 1
    assert ledger.wallet(wallet).balance == 0


def test_seed_failure_rolls_back_wallet_funding_account_entries_and_event(
    demo: tuple[LedgerService, str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    ledger, wallet, database = demo
    args = ["seed", "--wallet", wallet, "--amount", "100"]
    with closing(connect(database, isolation_level=None)) as db:
        db.execute(
            "CREATE TRIGGER seed_probe BEFORE INSERT ON events "
            "BEGIN SELECT RAISE(ABORT,'seed probe'); END"
        )
        assert main(args) == 1
        assert "seed probe" not in capsys.readouterr().err
        assert ledger.wallet(wallet).balance == 0
        assert db.execute("SELECT COUNT(*) FROM accounts").fetchone() == (1,)
        assert db.execute("SELECT COUNT(*) FROM transactions").fetchone() == (0,)
        assert db.execute("SELECT COUNT(*) FROM entries").fetchone() == (0,)
        assert db.execute("SELECT COUNT(*) FROM events").fetchone() == (0,)
        db.execute("DROP TRIGGER seed_probe")
    assert main(args) == 0
    assert ledger.wallet(wallet).balance == 100
