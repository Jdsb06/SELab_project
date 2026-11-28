from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from hypothesis import given, settings
from hypothesis import strategies as st

from app.application.ledger import LedgerService, Transfer
from app.application.reconciliation import reconcile
from app.providers.sqlite import SQLiteProvider


@settings(max_examples=24, deadline=None)
@given(st.lists(st.tuples(st.booleans(), st.integers(1, 30)), min_size=1, max_size=12))
def test_reconciliation_matches_model_and_detects_balance_drift(
    operations: list[tuple[bool, int]],
) -> None:
    with TemporaryDirectory(prefix="reconcile-property-") as directory:
        provider = SQLiteProvider(str(Path(directory) / "ledger.sqlite"))
        provider.initialize()
        ledger = LedgerService(provider)
        wallets = [ledger.create_wallet("INR").id for _ in range(2)]
        opening = sum(amount for _, amount in operations)
        expected = dict.fromkeys(wallets, opening)
        for wallet in wallets:
            ledger.seed(wallet, opening)
        for number, (direction, amount) in enumerate(operations):
            source, target = wallets[:: -1 if direction else 1]
            ledger.transfer(Transfer(source, target, "INR", amount), f"operation-{number}")
            expected[source] -= amount
            expected[target] += amount
        report = reconcile(provider)
        assert report.status == "ok"
        assert report.debit_totals == report.credit_totals == {"INR": 3 * opening}
        assert {row.wallet_id: row.ledger_balance for row in report.wallet_comparisons} == expected
        with closing(provider.connect()) as connection:
            connection.execute("UPDATE accounts SET balance=balance+1 WHERE id=?", (wallets[0],))
        broken = reconcile(provider)
        assert broken.status == "mismatch"
        assert len(broken.mismatches) == 1 and broken.mismatches[0].wallet_id == wallets[0]
