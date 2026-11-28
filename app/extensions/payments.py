"""Owner-scoped payment workflow using the same atomic ledger unit of work."""

import hashlib
from dataclasses import asdict, replace
from datetime import timedelta

from app.application.ledger import LedgerError, LedgerService, _amount, _json, _replay, _wallet
from app.domain.ledger import Currency
from app.providers.interfaces import Clock, IdGenerator, StoredResponse
from app.providers.merchants import MerchantProvider, MerchantSession, PaymentRecord


class PaymentService(LedgerService):
    provider: MerchantProvider

    def __init__(
        self, provider: MerchantProvider, clock: Clock | None = None, ids: IdGenerator | None = None
    ) -> None:
        super().__init__(provider, clock, ids)
        self.provider = provider

    def _owned(self, session: MerchantSession, owner: str, id: str) -> PaymentRecord:
        intent = session.intent(id)
        if intent is None:
            raise LedgerError("not_found", "Payment intent not found")
        account = session.account(intent.merchant_account_id)
        if account is None or account.kind != "MERCHANT" or account.user_id != owner:
            raise LedgerError("forbidden", "Resource belongs to another merchant")
        if (
            intent.status == "AUTHORIZED"
            and intent.expires_at is not None
            and intent.expires_at <= self._time()
        ):
            return replace(intent, status="EXPIRED")
        return intent

    def _claim(
        self,
        session: MerchantSession,
        owner: str,
        operation: str,
        id: str,
        key: str,
        payload: object,
    ) -> tuple[str, StoredResponse | None]:
        scope = f"v1:{operation}:{owner}:{id}"
        digest = hashlib.sha256(_json({"scope": scope, "payload": payload}).encode()).hexdigest()
        return scope, _replay(session, scope, key, digest)

    def _save(
        self, session: MerchantSession, scope: str, key: str, intent: PaymentRecord
    ) -> StoredResponse:
        session.save_intent(intent)
        response = StoredResponse(_json(asdict(intent)), 201)
        session.complete(scope, key, response, intent.capture_txn_id)
        return response

    def create(
        self, owner: str, merchant_account_id: str, currency: Currency, amount_minor: int, key: str
    ) -> StoredResponse:
        _amount(amount_minor, currency)
        with self.provider.write() as session:
            scope, replay = self._claim(
                session,
                owner,
                "intent-create",
                "",
                key,
                [merchant_account_id, currency, amount_minor],
            )
            if replay is not None:
                return replay
            account = session.account(merchant_account_id)
            if account is None:
                raise LedgerError("not_found", "Merchant account not found")
            if account.kind != "MERCHANT" or account.user_id != owner:
                raise LedgerError("forbidden", "Resource belongs to another merchant")
            if account.currency != currency:
                raise LedgerError(
                    "currency_mismatch", "Intent currency must match merchant account"
                )
            intent = PaymentRecord(
                self._id("pi"),
                merchant_account_id,
                None,
                currency,
                amount_minor,
                0,
                0,
                "CREATED",
                None,
                self._time(),
                None,
                0,
                None,
            )
            session.create_intent(intent)
            return self._save(session, scope, key, intent)

    def get(self, owner: str, id: str) -> PaymentRecord:
        with self.provider.read() as session:
            return self._owned(session, owner, id)

    def confirm(self, owner: str, id: str, payer_account_id: str, key: str) -> StoredResponse:
        with self.provider.write() as session:
            scope, replay = self._claim(session, owner, "intent-confirm", id, key, payer_account_id)
            if replay is not None:
                return replay
            intent = self._owned(session, owner, id)
            if intent.status != "CREATED":
                raise LedgerError("invalid_state", "Only a created intent can be authorized")
            payer = _wallet(session, payer_account_id)
            if payer.currency != intent.currency:
                raise LedgerError("currency_mismatch", "Payer currency must match the intent")
            now = self.clock.now()
            if payer.balance - session.reserved(payer.id, now.isoformat()) < intent.amount_minor:
                raise LedgerError("insufficient_funds", "Wallet has insufficient available funds")
            authorized = replace(
                intent,
                payer_account_id=payer.id,
                status="AUTHORIZED",
                expires_at=(now + timedelta(seconds=600)).isoformat(),
            )
            return self._save(session, scope, key, authorized)

    def capture(
        self, owner: str, id: str, key: str, amount_minor: int | None = None
    ) -> StoredResponse:
        with self.provider.write() as session:
            scope, replay = self._claim(session, owner, "intent-capture", id, key, amount_minor)
            if replay is not None:
                return replay
            intent = self._owned(session, owner, id)
            if intent.status != "AUTHORIZED":
                raise LedgerError("invalid_state", "Capture requires an unexpired authorization")
            if amount_minor is not None:
                _amount(amount_minor, intent.currency)
            if amount_minor is not None and amount_minor != intent.amount_minor:
                raise LedgerError(
                    "validation_error", "Capture must equal the full authorized amount"
                )
            assert intent.payer_account_id is not None
            payer = _wallet(session, intent.payer_account_id)
            merchant = session.account(intent.merchant_account_id)
            assert merchant is not None
            captured = replace(intent, status="CAPTURED", captured_minor=intent.amount_minor)
            session.save_intent(captured)
            txn_id, response = self._post(
                session, payer, merchant, _amount(intent.amount_minor, intent.currency), "CAPTURE"
            )
            session.save_intent(replace(captured, capture_txn_id=txn_id))
            session.complete(scope, key, response, txn_id)
            return response

    def cancel(self, owner: str, id: str, key: str) -> StoredResponse:
        with self.provider.write() as session:
            scope, replay = self._claim(session, owner, "intent-cancel", id, key, None)
            if replay is not None:
                return replay
            intent = self._owned(session, owner, id)
            if intent.status not in ("CREATED", "AUTHORIZED"):
                raise LedgerError("invalid_state", "Only uncaptured live intents can be cancelled")
            return self._save(session, scope, key, replace(intent, status="CANCELLED"))
