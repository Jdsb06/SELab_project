"""Merchant lifecycle and credential authentication over provider ports."""

import hashlib
import re
from dataclasses import asdict

from app.application.ledger import LedgerError, SystemClock, UUIDGenerator
from app.domain.ledger import Currency
from app.providers.interfaces import Clock, IdGenerator
from app.providers.merchants import Credential, MerchantProfile, MerchantProvider, MerchantSession


def key_digest(key: str) -> str:
    if re.fullmatch(r"mk_[A-Za-z0-9_-]{32,125}", key) is None:
        raise LedgerError("invalid_api_key", "Invalid merchant key")
    return hashlib.sha256(key.encode()).hexdigest()


class MerchantService:
    def __init__(
        self, provider: MerchantProvider, clock: Clock | None = None, ids: IdGenerator | None = None
    ) -> None:
        self.provider = provider
        self.clock = clock or SystemClock()
        self.ids = ids or UUIDGenerator()

    def _new_key(self, session: MerchantSession, owner: str, digest: str) -> Credential:
        if session.key_exists(digest):
            raise LedgerError("validation_error", "Credential cannot be reused")
        now = self.clock.now().isoformat()
        credential = Credential("key_" + self.ids.new_id(), owner, None, now)
        session.add_credential(credential.id, owner, digest, now)
        return credential

    def provision(self, name: str, currency: Currency, key: str) -> dict[str, str]:
        digest = key_digest(key)
        if not name.strip() or len(name) > 200 or currency not in ("INR", "USD"):
            raise LedgerError("validation_error", "Invalid merchant name or currency")
        with self.provider.write() as session:
            owner, account_id = "mer_" + self.ids.new_id(), "mac_" + self.ids.new_id()
            now = self.clock.now().isoformat()
            session.create_merchant(owner, name, now)
            session.create_account(account_id, owner, currency, "MERCHANT", now)
            credential = self._new_key(session, owner, digest)
            return {"merchant_id": owner, "account_id": account_id, "key_id": credential.id}

    def authenticate(self, key: str) -> str:
        digest = key_digest(key)
        with self.provider.read() as session:
            owner = session.credential_owner(digest)
            if owner is None or session.merchant_name(owner) is None:
                raise LedgerError("invalid_api_key", "Invalid merchant key")
            return owner

    def profile(self, principal: str, owner: str) -> MerchantProfile:
        if principal != owner:
            raise LedgerError("forbidden", "Resource belongs to another merchant")
        with self.provider.read() as session:
            name = session.merchant_name(owner)
            if name is None:
                raise LedgerError("not_found", "Merchant not found")
            return {
                "id": owner,
                "name": name,
                "accounts": [asdict(a) for a in session.merchant_accounts(owner)],
            }

    def credentials(self, owner: str) -> list[Credential]:
        with self.provider.read() as session:
            if session.merchant_name(owner) is None:
                raise LedgerError("not_found", "Merchant not found")
            return session.credentials(owner)

    def rotate(self, owner: str, key_id: str, key: str) -> Credential:
        digest = key_digest(key)
        with self.provider.write() as session:
            previous = session.credential(key_id)
            if previous is None or previous.merchant_id != owner or previous.revoked_at:
                raise LedgerError("not_found", "Active merchant credential not found")
            replacement = self._new_key(session, owner, digest)
            session.revoke_credential(key_id, self.clock.now().isoformat())
            return replacement

    def revoke(self, key_id: str, owner: str | None = None) -> None:
        with self.provider.write() as session:
            previous = session.credential(key_id)
            if previous is None or (owner is not None and previous.merchant_id != owner):
                raise LedgerError("not_found", "Merchant credential not found")
            session.revoke_credential(key_id, self.clock.now().isoformat())
