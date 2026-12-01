import hashlib
from dataclasses import replace

from app.application.ledger import Transfer


def test_transfer_fingerprint_binds_each_field_to_the_operation() -> None:
    request = Transfer("wal_source", "wal_target", "INR", 10)
    canonical = (
        b'{"amount_minor":10,"currency":"INR","destination_account_id":"wal_target",'
        b'"operation":"v1:transfers:public","source_account_id":"wal_source"}'
    )
    assert request.fingerprint() == hashlib.sha256(canonical).hexdigest()
    variants = [
        replace(request, source_account_id="wal_other"),
        replace(request, destination_account_id="wal_other"),
        replace(request, currency="USD"),
        replace(request, amount_minor=11),
    ]
    assert len({request.fingerprint(), *(variant.fingerprint() for variant in variants)}) == 5
