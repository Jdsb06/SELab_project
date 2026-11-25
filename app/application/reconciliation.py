"""Calculate reconciliation from a single read-only ledger snapshot."""

from collections import defaultdict
from dataclasses import dataclass
from typing import Literal

from app.domain.ledger import Currency, Direction
from app.providers.interfaces import LedgerProvider, StorageError


class ReconciliationFailed(StorageError):
    """The committed ledger could not be scanned completely."""


@dataclass(frozen=True, slots=True)
class Discrepancy:
    code: str
    currency: Currency
    expected_minor: int
    actual_minor: int
    txn_id: str | None = None
    wallet_id: str | None = None


@dataclass(frozen=True, slots=True)
class WalletComparison:
    wallet_id: str
    currency: Currency
    stored_balance: int
    ledger_balance: int
    matches: bool


@dataclass(frozen=True, slots=True)
class Report:
    status: Literal["ok", "mismatch"]
    debit_totals: dict[Currency, int]
    credit_totals: dict[Currency, int]
    wallet_comparisons: list[WalletComparison]
    account_count: int
    transaction_count: int
    mismatches: list[Discrepancy]


def reconcile(provider: LedgerProvider) -> Report:
    discrepancies: list[Discrepancy] = []
    totals: dict[tuple[Currency, Direction], int] = defaultdict(int)
    grouped: dict[tuple[str, Currency, Direction], int] = defaultdict(int)
    posted_balances: dict[tuple[str, Currency], int] = defaultdict(int)
    groups: set[tuple[str, Currency]] = set()
    try:
        with provider.read() as snapshot:
            accounts = {account.id: account for account in snapshot.accounts()}
            transactions = snapshot.transaction_currencies()
            for posting in snapshot.postings():
                currency, direction = posting.currency, posting.direction
                amount, txn_id = posting.amount_minor, posting.txn_id
                totals[currency, direction] += amount
                grouped[txn_id, currency, direction] += amount
                posted_balances[posting.account_id, currency] += (
                    amount if direction == "CREDIT" else -amount
                )
                groups.add((txn_id, currency))
                account = accounts.get(posting.account_id)
                if account is None or account.currency != currency:
                    discrepancies.append(
                        Discrepancy(
                            "posting_account_mismatch",
                            currency,
                            0,
                            amount,
                            txn_id=txn_id,
                            wallet_id=posting.account_id,
                        )
                    )
    except StorageError as error:
        raise ReconciliationFailed("Could not scan the committed ledger") from error

    for txn_id, currency in transactions.items():
        if (txn_id, currency) not in groups:
            discrepancies.append(Discrepancy("missing_entries", currency, 2, 0, txn_id=txn_id))
    for txn_id, currency in sorted(groups):
        debit = grouped[txn_id, currency, "DEBIT"]
        credit = grouped[txn_id, currency, "CREDIT"]
        if transactions.get(txn_id) != currency:
            discrepancies.append(
                Discrepancy(
                    "posting_transaction_mismatch", currency, 0, debit + credit, txn_id=txn_id
                )
            )
        if debit != credit:
            discrepancies.append(
                Discrepancy("unbalanced_transaction", currency, debit, credit, txn_id=txn_id)
            )

    comparisons: list[WalletComparison] = []
    for account in accounts.values():
        is_wallet = account.kind == "USER_WALLET"
        posted = posted_balances[account.id, account.currency]
        matches = account.balance == posted
        if is_wallet:
            comparisons.append(
                WalletComparison(account.id, account.currency, account.balance, posted, matches)
            )
        if not matches:
            discrepancies.append(
                Discrepancy(
                    "wallet_balance_mismatch" if is_wallet else "account_balance_mismatch",
                    account.currency,
                    posted,
                    account.balance,
                    wallet_id=account.id,
                )
            )
    currencies = sorted({currency for currency, _ in totals})
    return Report(
        "mismatch" if discrepancies else "ok",
        {currency: totals[currency, "DEBIT"] for currency in currencies},
        {currency: totals[currency, "CREDIT"] for currency in currencies},
        comparisons,
        len(accounts),
        len(transactions),
        discrepancies,
    )
