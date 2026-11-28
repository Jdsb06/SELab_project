"""Core wallet, seed, and transfer use cases over a shared ledger unit of work."""

import hashlib
import json
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from uuid import uuid4

from app.domain.ledger import Currency, Entry, Money, Transaction, TransactionKind
from app.providers.interfaces import (
    Account,
    Clock,
    IdGenerator,
    LedgerProvider,
    LedgerSession,
    StorageError,
    StoredResponse,
)

TRANSFER_SCOPE = "v1:transfers:public"
CORE_TRANSACTION_KINDS = ("TRANSFER", "SEED", "REVERSAL")


class LedgerError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class SystemClock(Clock):
    def now(self) -> datetime:
        return datetime.now(UTC)


class UUIDGenerator(IdGenerator):
    def new_id(self) -> str:
        return uuid4().hex


@dataclass(frozen=True, slots=True)
class Transfer:
    source_account_id: str
    destination_account_id: str
    currency: Currency
    amount_minor: int

    def fingerprint(self) -> str:
        body = {"operation": TRANSFER_SCOPE, **asdict(self)}
        return hashlib.sha256(_json(body).encode("utf-8")).hexdigest()


def _json(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _amount(value: int, currency: Currency) -> Money:
    try:
        money = Money(value, currency)
    except (ValueError, OverflowError) as error:
        raise LedgerError("validation_error", "Invalid amount or currency") from error
    if money.amount_minor <= 0:
        raise LedgerError("validation_error", "Amount must be positive")
    return money


def _wallet(session: LedgerSession, wallet_id: str) -> Account:
    account = session.account(wallet_id)
    if account is None or account.kind != "USER_WALLET":
        raise LedgerError("not_found", "Wallet not found")
    return account


def _replay(
    session: LedgerSession, scope: str, key: str, request_hash: str
) -> StoredResponse | None:
    existing = session.claim(scope, key, request_hash)
    if existing is None:
        return None
    if existing.request_hash != request_hash:
        raise LedgerError("idempotency_conflict", "Key already used for another request")
    if existing.response is None:
        raise LedgerError("in_flight", "The request is still in flight")
    return existing.response


def _transaction_payload(
    transaction: Transaction, reversed_by: str | None = None
) -> dict[str, object]:
    return {
        "id": transaction.id,
        "type": transaction.kind,
        "currency": transaction.currency,
        "reversal_of": transaction.reversal_of,
        "reversed_by": reversed_by,
        "entries": [
            {
                "account_id": entry.account_id,
                "direction": entry.direction,
                "amount_minor": entry.money.amount_minor,
            }
            for entry in transaction.entries
        ],
        "created_at": transaction.created_at,
    }


class LedgerService:
    def __init__(
        self,
        provider: LedgerProvider,
        clock: Clock | None = None,
        ids: IdGenerator | None = None,
    ) -> None:
        self.provider = provider
        self.clock = clock if clock is not None else SystemClock()
        self.ids = ids if ids is not None else UUIDGenerator()

    def _id(self, prefix: str) -> str:
        return f"{prefix}_{self.ids.new_id()}"

    def _time(self) -> str:
        return self.clock.now().isoformat()

    def create_wallet(self, currency: Currency, user_id: str | None = None) -> Account:
        with self.provider.write() as session:
            now = self._time()
            if user_id is None:
                user_id = self._id("usr")
                session.create_user(user_id, now)
            elif not session.user_exists(user_id):
                raise LedgerError("not_found", "User not found")
            wallet_id = self._id("wal")
            session.create_account(wallet_id, user_id, currency, "USER_WALLET", now)
            return Account(wallet_id, user_id, currency, "USER_WALLET", 0, now)

    def wallet(self, wallet_id: str) -> Account:
        with self.provider.read() as session:
            return _wallet(session, wallet_id)

    def transfer(self, data: Transfer, key: str) -> StoredResponse:
        money = _amount(data.amount_minor, data.currency)
        request_hash = data.fingerprint()
        with self.provider.write() as session:
            replay = _replay(session, TRANSFER_SCOPE, key, request_hash)
            if replay is not None:
                return replay
            if data.source_account_id == data.destination_account_id:
                raise LedgerError("validation_error", "Transfer requires two different wallets")
            source = _wallet(session, data.source_account_id)
            destination = _wallet(session, data.destination_account_id)
            txn_id, response = self._post(session, source, destination, money, "TRANSFER")
            session.complete(TRANSFER_SCOPE, key, response, txn_id)
            return response

    def seed(self, wallet_id: str, amount_minor: int) -> StoredResponse:
        with self.provider.write() as session:
            wallet = _wallet(session, wallet_id)
            money = _amount(amount_minor, wallet.currency)
            if wallet.balance or session.has_entries(wallet_id):
                raise LedgerError("wallet_already_used", "Opening funds require an unused wallet")
            funding_id = f"system_funding_{wallet.currency.lower()}"
            funding = session.account(funding_id)
            if funding is None:
                now = self._time()
                session.create_account(funding_id, None, wallet.currency, "SYSTEM_FUNDING", now)
                funding = Account(funding_id, None, wallet.currency, "SYSTEM_FUNDING", 0, now)
            elif funding.kind != "SYSTEM_FUNDING":
                raise StorageError("Configured funding account has an invalid kind")
            _, response = self._post(session, funding, wallet, money, "SEED")
            return response

    def transaction(self, txn_id: str, *, core_only: bool = False) -> dict[str, object]:
        with self.provider.read() as session:
            record = session.transaction(txn_id)
            if record is None or (
                core_only and record.transaction.kind not in CORE_TRANSACTION_KINDS
            ):
                raise LedgerError("not_found", "Transaction not found")
            return _transaction_payload(record.transaction, record.reversed_by)

    def reverse(self, txn_id: str, key: str, reason: str | None = None) -> StoredResponse:
        scope = f"v1:reversals:public:{txn_id}"
        request_hash = hashlib.sha256(
            _json({"operation": scope, "reason": reason}).encode("utf-8")
        ).hexdigest()
        with self.provider.write() as session:
            replay = _replay(session, scope, key, request_hash)
            if replay is not None:
                return replay
            record = session.transaction(txn_id)
            if record is None or record.transaction.kind not in CORE_TRANSACTION_KINDS:
                raise LedgerError("not_found", "Transaction not found")
            original = record.transaction
            if original.kind not in ("TRANSFER", "SEED"):
                raise LedgerError("validation_error", "Only transfers and seeds can be reversed")
            if record.reversed_by is not None:
                raise LedgerError("already_reversed", "Transaction already reversed")
            entries = tuple(
                Entry(
                    self._id("ent"),
                    entry.account_id,
                    "CREDIT" if entry.direction == "DEBIT" else "DEBIT",
                    entry.money,
                )
                for entry in original.entries
            )
            accounts = {}
            for entry in entries:
                account = session.account(entry.account_id)
                if account is None:
                    raise StorageError("Missing committed posting account")
                accounts[account.id] = account
            reversal = Transaction(
                self._id("txn"),
                "REVERSAL",
                original.currency,
                entries,
                self._time(),
                reversal_of=original.id,
            )
            response = self._record(session, reversal, accounts)
            session.complete(scope, key, response, reversal.id)
            return response

    def _post(
        self,
        session: LedgerSession,
        source: Account,
        destination: Account,
        money: Money,
        kind: TransactionKind,
    ) -> tuple[str, StoredResponse]:
        entries = (
            Entry(self._id("ent"), source.id, "DEBIT", money),
            Entry(self._id("ent"), destination.id, "CREDIT", money),
        )
        transaction = Transaction(
            self._id("txn"),
            kind,
            money.currency,
            entries,
            self._time(),
            seed_account_id=destination.id if kind == "SEED" else None,
        )
        return transaction.id, self._record(
            session, transaction, {source.id: source, destination.id: destination}
        )

    def _record(
        self, session: LedgerSession, transaction: Transaction, accounts: dict[str, Account]
    ) -> StoredResponse:
        if any(account.currency != transaction.currency for account in accounts.values()):
            raise LedgerError("currency_mismatch", "All accounts must use the transaction currency")
        deltas: dict[str, int] = defaultdict(int)
        for entry in transaction.entries:
            amount = entry.money.amount_minor
            deltas[entry.account_id] += amount if entry.direction == "CREDIT" else -amount
        balances = {}
        for id, delta in deltas.items():
            account = accounts[id]
            reserved = session.reserved(id, transaction.created_at) if delta < 0 else 0
            if account.kind != "SYSTEM_FUNDING" and account.balance + delta < reserved:
                raise LedgerError("insufficient_funds", "Wallet has insufficient funds")
            try:
                balance = Money(account.balance, account.currency) + Money(delta, account.currency)
            except OverflowError as error:
                raise LedgerError(
                    "validation_error", "Resulting balance exceeds the allowed range"
                ) from error
            balances[id] = balance.amount_minor
        session.append(transaction, balances)
        body = _json(_transaction_payload(transaction))
        session.record_event(self._id("evt"), transaction, body)
        return StoredResponse(body, 201)
