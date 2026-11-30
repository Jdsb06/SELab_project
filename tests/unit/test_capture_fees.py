import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.domain.fees import basis_point_fee
from app.domain.ledger import INT64_MAX
from app.extensions.config import ExtensionConfig


@given(st.integers(min_value=1, max_value=INT64_MAX), st.integers(min_value=0, max_value=10000))
def test_exact_checked_basis_points(amount: int, bps: int) -> None:
    fee = basis_point_fee(amount, "INR", bps)
    assert fee.amount_minor == amount * bps // 10000
    assert 0 <= fee.amount_minor <= amount


@pytest.mark.parametrize(
    "amount,bps,expected",
    [
        (1, 9999, 0),
        (101, 250, 2),
        (100, 10000, 100),
        (INT64_MAX, 10000, INT64_MAX),
        (INT64_MAX, 0, 0),
    ],
)
def test_rounding_and_int64_boundaries(amount: int, bps: int, expected: int) -> None:
    assert basis_point_fee(amount, "USD", bps).amount_minor == expected


@pytest.mark.parametrize(
    "amount,bps", [(0, 1), (-1, 1), (INT64_MAX + 1, 1), (100, -1), (100, 10001), (100, True)]
)
def test_invalid_fee_arguments(amount: int, bps: int) -> None:
    with pytest.raises((ValueError, OverflowError)):
        basis_point_fee(amount, "INR", bps)


@pytest.mark.parametrize("value", ["-1", "10001", "1.5", "NaN", ""])
def test_fee_config_rejects_invalid_values(value: str) -> None:
    with pytest.raises(ValueError):
        ExtensionConfig.parse("merchants,payments,fees", value)


def test_disabled_fee_is_zero() -> None:
    assert ExtensionConfig.parse("merchants,payments", "500").fee_bps == 0
    assert ExtensionConfig.parse("merchants,payments,fees", "500").fee_bps == 500


def test_rounding_sweep_conserves_gross_and_matches_euclidean_quotient() -> None:
    for bps in (0, 1, 125, 250, 9999, 10000):
        for gross in range(1, 20_001):
            fee = basis_point_fee(gross, "INR", bps).amount_minor
            net = gross - fee
            remainder = gross * bps - fee * 10000
            assert 0 <= remainder < 10000
            assert 0 <= net <= gross and fee + net == gross


def test_fee_argument_errors_distinguish_capture_amount_and_rate() -> None:
    with pytest.raises(ValueError, match="^Capture amount must be positive$"):
        basis_point_fee(0, "USD", 250)
    with pytest.raises(
        ValueError, match="^Fee basis points must be an integer from 0 through 10000$"
    ):
        basis_point_fee(99, "INR", 10001)
    assert basis_point_fee(1000, "USD", 250).currency == "USD"
