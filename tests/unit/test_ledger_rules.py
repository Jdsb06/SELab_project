from collections.abc import Callable
from operator import add, sub
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.domain.ledger import INT64_MAX, INT64_MIN, Entry, Money, Transaction
from tools.check_domain_money import violations


def test_exact_minor_units_and_no_float_arithmetic() -> None:
    assert 0.1 + 0.2 != 0.3
    assert Money(10, "USD") + Money(20, "USD") == Money(30, "USD")
    with pytest.raises(ValueError):
        Money(0.1, "USD")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        Money(True, "INR")
    assert violations(Path("app/domain")) == []


def test_ast_gate_catches_float_usage(tmp_path: Path) -> None:
    module = tmp_path / "money.py"
    module.write_text("initial = 0.1\namount: float = float(3)\n")
    assert {line for _, line in violations(tmp_path)} == {1, 2}


@given(st.integers(INT64_MIN, INT64_MAX), st.integers(INT64_MIN, INT64_MAX))
def test_checked_commutativity_and_subtraction(left: int, right: int) -> None:
    a, b = Money(left, "INR"), Money(right, "INR")
    operations: tuple[tuple[int, Callable[[Money, Money], Money]], ...] = (
        (left + right, add),
        (left - right, sub),
    )
    for raw, operation in operations:
        if INT64_MIN <= raw <= INT64_MAX:
            assert operation(a, b).amount_minor == raw
        else:
            with pytest.raises(OverflowError):
                operation(a, b)
    if INT64_MIN <= left + right <= INT64_MAX:
        assert a + b == b + a


def test_currency_and_signed_range_are_required() -> None:
    with pytest.raises(ValueError):
        Money(1, "EUR")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        Money(1, "USD") + Money(1, "INR")
    with pytest.raises(ValueError):
        Money(1, "USD") - Money(1, "INR")
    with pytest.raises(OverflowError):
        Money(INT64_MAX + 1, "USD")
    with pytest.raises(OverflowError):
        Money(INT64_MIN - 1, "USD")


@given(st.integers(1, INT64_MAX), st.integers(1, INT64_MAX))
def test_balanced_postings_conserve_value(balance: int, amount: int) -> None:
    money = Money(amount, "INR")
    debit = Entry("e_a", "wal_a", "DEBIT", money)
    credit = Entry("e_b", "wal_b", "CREDIT", money)
    t = Transaction("txn_test", "TRANSFER", "INR", (debit, credit), "timestamp")
    assert t.entries == (debit, credit)
    assert (Money(balance, "INR") - debit.money + credit.money).amount_minor == balance


def test_reject_invalid_postings() -> None:
    debit = Entry("e_a", "wal_a", "DEBIT", Money(20, "INR"))
    with pytest.raises(ValueError):
        Entry("e", "wal_b", "CREDIT", Money(0, "INR"))
    with pytest.raises(ValueError):
        Entry("e", "wal_b", "SIDEWAYS", Money(1, "INR"))  # type: ignore[arg-type]
    for entries in (
        (),
        (debit,),
        (debit, Entry("e_b", "wal_b", "CREDIT", Money(19, "INR"))),
        (debit, Entry("e_b", "wal_b", "CREDIT", Money(20, "USD"))),
    ):
        with pytest.raises(ValueError):
            Transaction("txn_test", "TRANSFER", "INR", entries, "timestamp")


def test_ast_gate_command_status(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from tools.check_domain_money import main

    monkeypatch.chdir(tmp_path)
    directory = tmp_path / "app/domain"
    directory.mkdir(parents=True)
    assert main() == 0
    (directory / "money.py").write_text("amount = float(3)\n")
    assert main() == 1
