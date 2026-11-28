"""Synchronous simulated settlement through the ledger transaction boundary."""

import hashlib
import json

from app.application.ledger import (
    LedgerError,
    LedgerService,
    _amount,
    _json,
    _replay,
    _transaction_payload,
)
from app.domain.ledger import Currency
from app.providers.interfaces import Account, StorageError, StoredResponse


class PayoutService(LedgerService):
    def create(
        self, owner: str, account_id: str, currency: Currency, amount_minor: int, key: str
    ) -> StoredResponse:
        money = _amount(amount_minor, currency)
        scope = f"v1:payouts:{owner}"
        fingerprint = hashlib.sha256(
            _json([account_id, currency, amount_minor]).encode()
        ).hexdigest()
        with self.provider.write() as session:
            replay = _replay(session, scope, key, fingerprint)
            if replay is not None:
                return replay
            account = session.account(account_id)
            if account is None or account.kind != "MERCHANT" or account.user_id != owner:
                raise LedgerError("not_found", "Merchant account not found")
            if account.currency != currency:
                raise LedgerError(
                    "currency_mismatch", "Payout currency must match merchant account"
                )
            destination_id = f"settlement_{currency.lower()}"
            destination = session.account(destination_id)
            if destination is None:
                now = self._time()
                session.create_account(destination_id, None, currency, "SETTLEMENT", now)
                destination = Account(destination_id, None, currency, "SETTLEMENT", 0, now)
            elif destination.kind != "SETTLEMENT" or destination.user_id is not None:
                raise StorageError("Invalid settlement account")
            payout_id, posting = self._post(session, account, destination, money, "PAYOUT")
            response = StoredResponse(
                _json(
                    {"id": payout_id, "status": "SETTLED", "transaction": json.loads(posting.body)}
                ),
                201,
            )
            session.complete(scope, key, response, payout_id)
            return response

    def get(self, owner: str, payout_id: str) -> dict[str, object]:
        with self.provider.read() as session:
            record = session.transaction(payout_id)
            if record is None or record.transaction.kind != "PAYOUT":
                raise LedgerError("not_found", "Payout not found")
            for entry in record.transaction.entries:
                account = session.account(entry.account_id)
                if (
                    entry.direction == "DEBIT"
                    and account is not None
                    and account.kind == "MERCHANT"
                    and account.user_id == owner
                ):
                    return {
                        "id": payout_id,
                        "status": "SETTLED",
                        "transaction": _transaction_payload(record.transaction),
                    }
            raise LedgerError("not_found", "Payout not found")
