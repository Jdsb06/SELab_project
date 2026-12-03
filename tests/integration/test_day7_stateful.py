import json
import os
from collections import Counter
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from hypothesis import settings
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, invariant, rule, run_state_machine_as_test

from app.application.ledger import LedgerError, LedgerService, Transfer
from app.application.reconciliation import reconcile
from app.domain.ledger import Currency
from app.extensions.merchants import MerchantService
from app.extensions.payments import PaymentService
from app.extensions.payouts import PayoutService
from app.providers.interfaces import StoredResponse
from app.providers.sqlite import SQLiteProvider

CURRENCIES = st.sampled_from(["INR", "USD"])
AMOUNTS = st.integers(1, 200)
SLOTS = st.integers(0, 63)


class FinancialLedgerMachine(RuleBasedStateMachine):
    def __init__(self) -> None:
        super().__init__()
        self.temp = TemporaryDirectory()
        self.provider = SQLiteProvider(str(Path(self.temp.name) / "state.sqlite"))
        self.provider.initialize()
        self.ledger = LedgerService(self.provider)
        self.payments = PaymentService(self.provider, fee_bps=125)
        self.payouts = PayoutService(self.provider)
        merchant = MerchantService(self.provider).provision("Model", "INR", "mk_" + "s" * 40)
        self.owner = merchant["merchant_id"]
        self.merchant = merchant["account_id"]
        self.wallets = {"INR": self._wallet_pair("INR"), "USD": self._wallet_pair("USD")}
        self.transfers: list[tuple[Transfer, str, StoredResponse]] = []
        self.reversible: list[str] = []
        self.intents: list[str] = []
        self.capture_keys: dict[str, str] = {}
        self.entries: dict[str, tuple[object, ...]] = {}
        self.serial = 0

    def _wallet_pair(self, currency: Currency) -> list[str]:
        funded, target = [self.ledger.create_wallet(currency).id for _ in range(2)]
        self.ledger.seed(funded, 250)
        return [funded, target]

    def _key(self) -> str:
        self.serial += 1
        return f"state-{self.serial}"

    def teardown(self) -> None:
        self.temp.cleanup()

    @rule(currency=CURRENCIES)
    def wallet(self, currency: Currency) -> None:
        self.wallets[currency].append(self.ledger.create_wallet(currency).id)

    @rule(currency=CURRENCIES, slot=SLOTS, amount=AMOUNTS)
    def seed_wallet(self, currency: Currency, slot: int, amount: int) -> None:
        wallets = self.wallets[currency]
        try:
            result = self.ledger.seed(wallets[slot % len(wallets)], amount)
        except LedgerError as error:
            assert error.code == "wallet_already_used"
        else:
            self.reversible.append(json.loads(result.body)["id"])

    @rule(currency=CURRENCIES, slot=SLOTS, amount=AMOUNTS)
    def transfer(self, currency: Currency, slot: int, amount: int) -> None:
        wallets = self.wallets[currency]
        source, destination = wallets[slot % len(wallets)], wallets[(slot + 1) % len(wallets)]
        payload = Transfer(source, destination, currency, amount)
        key = self._key()
        try:
            result = self.ledger.transfer(payload, key)
        except LedgerError as error:
            assert error.code == "insufficient_funds"
        else:
            self.transfers.append((payload, key, result))
            self.reversible.append(json.loads(result.body)["id"])

    @rule(slot=SLOTS)
    def replay(self, slot: int) -> None:
        if self.transfers:
            payload, key, result = self.transfers[slot % len(self.transfers)]
            assert (
                LedgerService(SQLiteProvider(self.provider.database)).transfer(payload, key)
                == result
            )

    @rule(slot=SLOTS)
    def reversal(self, slot: int) -> None:
        if self.reversible:
            txn_id = self.reversible[slot % len(self.reversible)]
            try:
                result = self.ledger.reverse(txn_id, self._key())
            except LedgerError as error:
                assert error.code in {"already_reversed", "insufficient_funds"}
            else:
                assert json.loads(result.body)["reversal_of"] == txn_id

    @rule(slot=SLOTS, amount=AMOUNTS)
    def authorize(self, slot: int, amount: int) -> None:
        payer = self.wallets["INR"][slot % len(self.wallets["INR"])]
        intent = json.loads(
            self.payments.create(self.owner, self.merchant, "INR", amount, self._key()).body
        )["id"]
        try:
            self.payments.confirm(self.owner, intent, payer, self._key())
        except LedgerError as error:
            assert error.code == "insufficient_funds"
        else:
            self.intents.append(intent)

    @rule(slot=SLOTS)
    def capture(self, slot: int) -> None:
        if self.intents:
            intent = self.intents[slot % len(self.intents)]
            key = self.capture_keys.setdefault(intent, self._key())
            response = self.payments.capture(self.owner, intent, key)
            assert self.payments.capture(self.owner, intent, key) == response

    @rule(slot=SLOTS, amount=AMOUNTS)
    def refund(self, slot: int, amount: int) -> None:
        if self.capture_keys:
            candidates = list(self.capture_keys)
            intent = candidates[slot % len(candidates)]
            payment = self.payments.get(self.owner, intent)
            with self.provider.read() as snapshot:
                account = snapshot.account(self.merchant)
            assert account is not None
            key = self._key()
            if payment.status == "REFUNDED":
                expected = "invalid_state"
            elif amount > payment.captured_minor - payment.refunded_minor:
                expected = "refund_limit"
            elif amount > account.balance:
                expected = "insufficient_funds"
            else:
                result = self.payments.refund(self.owner, intent, amount, key)
                assert json.loads(result.body)["type"] == "REFUND"
                assert self.payments.refund(self.owner, intent, amount, key) == result
                return
            with pytest.raises(LedgerError) as error:
                self.payments.refund(self.owner, intent, amount, key)
            assert error.value.code == expected

    @rule(amount=AMOUNTS)
    def payout(self, amount: int) -> None:
        try:
            self.payouts.create(self.owner, self.merchant, "INR", amount, self._key())
        except LedgerError as error:
            assert error.code == "insufficient_funds"

    @invariant()
    def accounting_and_immutability(self) -> None:
        with closing(self.provider.connect(read_only=True)) as connection:
            entries = {
                row[0]: row
                for row in connection.execute(
                    "SELECT id,txn_id,account_id,currency,direction,amount_minor FROM entries"
                )
            }
            accounts = connection.execute(
                "SELECT id,currency,kind,balance FROM accounts"
            ).fetchall()
            txn_ids = {row[0] for row in connection.execute("SELECT id FROM transactions")}
        assert all(entries.get(id) == row for id, row in self.entries.items())
        self.entries = entries
        credits: Counter[str] = Counter()
        debits: Counter[str] = Counter()
        by_account: Counter[str] = Counter()
        by_transaction: Counter[tuple[str, str]] = Counter()
        for _, txn, account, currency, direction, amount in entries.values():
            delta = amount if direction == "CREDIT" else -amount
            (credits if direction == "CREDIT" else debits)[currency] += amount
            by_account[account] += delta
            by_transaction[txn, currency] += delta
        assert {txn for txn, _ in by_transaction} == txn_ids
        assert all(value == 0 for value in by_transaction.values())
        assert credits == debits
        totals: Counter[str] = Counter()
        for id, currency, kind, balance in accounts:
            assert balance == by_account[id]
            assert kind != "USER_WALLET" or balance >= 0
            totals[currency] += balance
        assert all(value == 0 for value in totals.values())
        assert reconcile(self.provider).status == "ok"


@pytest.mark.stateful
def test_ledger_state_machine() -> None:
    run_state_machine_as_test(
        FinancialLedgerMachine,
        settings=settings(
            max_examples=int(os.environ.get("LEDGER_STATEFUL_EXAMPLES", "100")),
            stateful_step_count=24,
            deadline=None,
        ),
    )
