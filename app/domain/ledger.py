"""Integer-only accounting values and balanced, single-currency transactions."""

from dataclasses import dataclass
from typing import Literal

INT64_MIN = -(2**63)
INT64_MAX = 2**63 - 1
Currency = Literal["INR", "USD"]
Direction = Literal["DEBIT", "CREDIT"]
TransactionKind = Literal["TRANSFER", "SEED", "REVERSAL", "CAPTURE", "REFUND", "PAYOUT", "FEE"]


@dataclass(frozen=True, slots=True)
class Money:
    amount_minor: int
    currency: Currency

    def __post_init__(self) -> None:
        if type(self.amount_minor) is not int or self.currency not in ("INR", "USD"):
            raise ValueError("Money requires integer minor units in INR or USD")
        if not INT64_MIN <= self.amount_minor <= INT64_MAX:
            raise OverflowError("Amount outside signed 64-bit range")

    def __add__(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(self.amount_minor + other.amount_minor, self.currency)

    def __sub__(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(self.amount_minor - other.amount_minor, self.currency)

    def _check_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise ValueError("Cannot combine different currencies")


@dataclass(frozen=True, slots=True)
class Entry:
    id: str
    account_id: str
    direction: Direction
    money: Money

    def __post_init__(self) -> None:
        if self.money.amount_minor <= 0 or self.direction not in ("DEBIT", "CREDIT"):
            raise ValueError("Posting requires a positive debit or credit")


@dataclass(frozen=True, slots=True)
class Transaction:
    id: str
    kind: TransactionKind
    currency: Currency
    entries: tuple[Entry, ...]
    created_at: str
    seed_account_id: str | None = None
    reversal_of: str | None = None

    def __post_init__(self) -> None:
        if not self.entries or any(entry.money.currency != self.currency for entry in self.entries):
            raise ValueError("Postings must use the transaction currency")
        # Aggregate totals are exact intermediate integers, never written to an INTEGER column.
        delta = sum(
            entry.money.amount_minor if entry.direction == "CREDIT" else -entry.money.amount_minor
            for entry in self.entries
        )
        if delta:
            raise ValueError("Transaction debits and credits must balance")
