"""Owner-scoped statement queries over committed ledger postings."""

import hashlib
from dataclasses import asdict, dataclass
from datetime import date

from app.application.ledger import LedgerError, _json
from app.domain.ledger import TransactionKind
from app.providers.interfaces import LedgerProvider


@dataclass(frozen=True)
class StatementFilters:
    from_date: date | None
    through_date: date | None
    kind: TransactionKind | None
    cursor: str | None
    limit: int


class HistoryService:
    def __init__(self, provider: LedgerProvider) -> None:
        self.provider = provider

    def statement(
        self, account_id: str, filters: StatementFilters, owner: str | None
    ) -> dict[str, object]:
        start = filters.from_date.isoformat() if filters.from_date else None
        end = filters.through_date.isoformat() if filters.through_date else None
        if start and end and start > end:
            raise LedgerError("validation_error", "Statement start must precede its end")
        scope = hashlib.sha256(_json([account_id, start, end, filters.kind]).encode()).hexdigest()
        after = None
        if filters.cursor is not None:
            prefix, separator, after = filters.cursor.partition(".")
            if not separator or not after or prefix != scope:
                raise LedgerError("validation_error", "Invalid statement cursor")
        with self.provider.read() as session:
            account = session.account(account_id)
            kind = "USER_WALLET" if owner is None else "MERCHANT"
            if (
                account is None
                or account.kind != kind
                or (owner is not None and account.user_id != owner)
            ):
                raise LedgerError("not_found", "Account not found")
            if after is not None and not session.has_transaction(account_id, after):
                raise LedgerError("validation_error", "Invalid statement cursor")
            rows = session.statement(account_id, start, end, filters.kind, after, filters.limit + 1)
        more = len(rows) > filters.limit
        page = rows[: filters.limit]
        return {
            "account_id": account_id,
            "currency": account.currency,
            "from_date": start,
            "through_date": end,
            "items": [asdict(row) for row in page],
            "next_cursor": f"{scope}.{page[-1].id}" if more else None,
        }
