import json
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from threading import Barrier

import pytest

from app.application.ledger import LedgerError, LedgerService, Transfer
from app.application.reconciliation import reconcile
from app.extensions.merchants import MerchantService
from app.extensions.payments import PaymentService
from app.providers.interfaces import StoredResponse
from app.providers.sqlite import SQLiteProvider


def snapshot(provider: SQLiteProvider) -> tuple[list[tuple[object, ...]], ...]:
    with closing(provider.connect(read_only=True)) as connection:
        return tuple(
            connection.execute(f"SELECT * FROM {table} ORDER BY 1").fetchall()
            for table in (
                "accounts",
                "transactions",
                "entries",
                "events",
                "idempotency_keys",
                "payment_intents",
                "payment_refunds",
            )
        )


@pytest.fixture
def provider(tmp_path: Path) -> SQLiteProvider:
    result = SQLiteProvider(str(tmp_path / "matrix.sqlite"))
    result.initialize()
    return result


@pytest.mark.parametrize("change", ["same", "amount", "destination", "currency"])
@pytest.mark.parametrize("mode", ["sequential", "concurrent", "restart", "failed-first"])
def test_transfer_key_matrix(provider: SQLiteProvider, change: str, mode: str) -> None:
    ledger = LedgerService(provider)
    source, target, alternate = [ledger.create_wallet("INR").id for _ in range(3)]
    original = Transfer(source, target, "INR", 20)
    candidate = {
        "same": original,
        "amount": replace(original, amount_minor=21),
        "destination": replace(original, destination_account_id=alternate),
        "currency": replace(original, currency="USD"),
    }[change]
    key = "transfer-matrix"
    committed = original

    if mode == "failed-first":
        unseeded = snapshot(provider)
        with pytest.raises(LedgerError) as error:
            ledger.transfer(original, key)
        assert error.value.code == "insufficient_funds"
        assert snapshot(provider) == unseeded
        ledger.seed(source, 100)
        if change == "currency":
            before = snapshot(provider)
            with pytest.raises(LedgerError) as error:
                ledger.transfer(candidate, key)
            assert error.value.code == "currency_mismatch"
            assert snapshot(provider) == before
        else:
            committed = candidate
        expected = ledger.transfer(committed, key)
    else:
        ledger.seed(source, 100)
        if mode == "concurrent":
            gate = Barrier(2, timeout=5)

            def attempt(payload: Transfer) -> StoredResponse | str:
                gate.wait()
                try:
                    return LedgerService(provider).transfer(payload, key)
                except LedgerError as error:
                    return error.code

            with ThreadPoolExecutor(max_workers=2) as workers:
                first, second = list(workers.map(attempt, (original, candidate), timeout=10))
            if change == "same":
                assert isinstance(first, StoredResponse)
                assert second == first
                expected = first
            elif isinstance(first, StoredResponse):
                allowed = {"idempotency_conflict"}
                if change == "currency":
                    allowed.add("currency_mismatch")
                assert isinstance(second, str) and second in allowed
                expected = first
            else:
                assert first == "idempotency_conflict"
                assert change in {"amount", "destination"}
                assert isinstance(second, StoredResponse)
                committed, expected = candidate, second
        else:
            expected = ledger.transfer(original, key)
            if mode == "restart":
                ledger = LedgerService(SQLiteProvider(provider.database))

    before_replays = snapshot(provider)
    assert ledger.transfer(committed, key) == expected
    for variant in {original, candidate} - {committed}:
        with pytest.raises(LedgerError) as error:
            ledger.transfer(variant, key)
        assert error.value.code == "idempotency_conflict"
    assert snapshot(provider) == before_replays
    assert expected.status_code == 201
    assert ledger.wallet(source).balance == 100 - committed.amount_minor
    assert ledger.wallet(committed.destination_account_id).balance == committed.amount_minor
    untouched = alternate if committed.destination_account_id == target else target
    assert ledger.wallet(untouched).balance == 0
    report = reconcile(provider)
    assert report.status == "ok" and report.transaction_count == 2


@pytest.mark.parametrize("kind", ["transfer", "seed", "capture", "refund"])
@pytest.mark.parametrize(
    "scenario", ["fresh", "partly-spent", "already-reversed", "concurrent", "of-reversal"]
)
def test_reversal_matrix(provider: SQLiteProvider, kind: str, scenario: str) -> None:
    ledger = LedgerService(provider)
    source, target, sink = [ledger.create_wallet("INR").id for _ in range(3)]
    seed = ledger.seed(source, 100)
    owner: str | None = None
    merchant: str | None = None
    spend_from = source
    if kind == "transfer":
        original = ledger.transfer(Transfer(source, target, "INR", 100), "setup")
        spend_from = target
    elif kind in {"capture", "refund"}:
        shop = MerchantService(provider).provision("Matrix merchant", "INR", "mk_" + "m" * 40)
        owner, merchant = shop["merchant_id"], shop["account_id"]
        payments = PaymentService(provider)
        intent = json.loads(payments.create(owner, merchant, "INR", 100, "intent").body)["id"]
        payments.confirm(owner, intent, source, "confirm")
        original = payments.capture(owner, intent, "capture")
        if kind == "refund":
            original = payments.refund(owner, intent, 100, "refund")
    else:
        original = seed
    original_posting = json.loads(original.body)
    txn_id = original_posting["id"]
    core = kind in {"transfer", "seed"}

    def reverse(key: str, other_id: str = txn_id) -> StoredResponse | str:
        try:
            return LedgerService(provider).reverse(other_id, key)
        except LedgerError as error:
            return error.code

    if scenario == "partly-spent":
        if kind == "capture":
            assert owner is not None
            payments.refund(owner, intent, 1, "partial")
        else:
            ledger.transfer(Transfer(spend_from, sink, "INR", 1), "partial")
    if scenario in {"already-reversed", "of-reversal"}:
        first = reverse("first")
        if core:
            assert isinstance(first, StoredResponse)
            assert reverse("first") == first
            if scenario == "of-reversal":
                txn_id = json.loads(first.body)["id"]
        else:
            # Merchant postings have no public reversal; a first request cannot create one.
            assert first == "not_found"

    before = snapshot(provider)
    if scenario == "concurrent":
        gate = Barrier(2, timeout=5)

        def attempt(key: str) -> StoredResponse | str:
            gate.wait()
            return reverse(key, txn_id)

        with ThreadPoolExecutor(max_workers=2) as workers:
            outcomes = list(workers.map(attempt, ("second", "third"), timeout=10))
    else:
        outcomes = [reverse("second", txn_id)]

    posted = [result for result in outcomes if isinstance(result, StoredResponse)]
    codes = [result for result in outcomes if isinstance(result, str)]
    if not core:
        assert codes == ["not_found"] * len(outcomes)
    elif scenario in {"fresh", "concurrent"}:
        assert len(posted) == 1
        assert codes == (["already_reversed"] if scenario == "concurrent" else [])
        reversal = json.loads(posted[0].body)
        assert posted[0].status_code == 201
        assert reversal["reversal_of"] == original_posting["id"]
        assert {
            (entry["account_id"], entry["direction"], entry["amount_minor"])
            for entry in reversal["entries"]
        } == {
            (entry["account_id"], "CREDIT" if entry["direction"] == "DEBIT" else "DEBIT", 100)
            for entry in original_posting["entries"]
        }
        assert ledger.wallet(source).balance == (100 if kind == "transfer" else 0)
        assert ledger.wallet(target).balance == 0
        after = snapshot(provider)
        assert [len(after[i]) - len(before[i]) for i in range(1, 5)] == [1, 2, 1, 1]
    else:
        assert codes == [
            {
                "partly-spent": "insufficient_funds",
                "already-reversed": "already_reversed",
                "of-reversal": "validation_error",
            }[scenario]
        ]
    if not posted:
        assert snapshot(provider) == before
    assert ledger.transaction(original_posting["id"])["entries"] == original_posting["entries"]
    assert reconcile(provider).status == "ok"
