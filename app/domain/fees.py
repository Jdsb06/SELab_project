"""Checked minor-unit fee arithmetic with explicit downward rounding."""

from app.domain.ledger import Currency, Money


def validate_basis_points(bps: int) -> None:
    if type(bps) is not int or not 0 <= bps <= 10000:
        raise ValueError("Fee basis points must be an integer from 0 through 10000")


def basis_point_fee(amount_minor: int, currency: Currency, bps: int) -> Money:
    amount = Money(amount_minor, currency)
    if amount.amount_minor <= 0:
        raise ValueError("Capture amount must be positive")
    validate_basis_points(bps)
    whole, remainder = divmod(amount.amount_minor, 10000)
    return Money(whole * bps + remainder * bps // 10000, currency)
