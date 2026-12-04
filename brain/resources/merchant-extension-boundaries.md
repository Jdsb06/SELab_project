---
title: Merchant extension boundaries and authorization
type: research
created: 2026-12-05
requirements: [EXT-1, EXT-2, EXT-3, EXT-4, SE-6]
sources:
  - "docs/srs/SRS-1.2-amendment.md"
  - "docs/design/merchant-prerequisites.md"
  - "app/main.py"
  - "tests/integration/test_merchants.py"
  - "tests/integration/test_payments.py"
---

# Merchant extension boundaries and authorization

Startup checks the requested names in `LEDGER_EXTENSIONS` against the
supported extension configuration and dependencies. The composition root
wires the services to the ledger provider. Routes gated by disabled features
return 404, while the core ledger routes stay available. A startup flag
controls access to capabilities. Committed postings and unexpired
reservations still affect ledger calculations when the corresponding payment
routes are disabled. [Amendment](../../docs/srs/SRS-1.2-amendment.md) ·
[Composition root](../../app/main.py) ·
[Feature and hold tests](../../tests/integration/test_payments.py)

## Credentials, holds and posting

The local operator supplies a high-entropy merchant key. Storage keeps its
digest and the API exposes metadata. The authenticated key determines the
merchant scope, and a revoked key fails subsequent authentication.
[Provisioning contract](../../docs/design/merchant-prerequisites.md) ·
[Credential tests](../../tests/integration/test_merchants.py)

Confirmation reserves funds for 600 seconds without a ledger posting. Core
or extension debits account for the reservation. A valid capture consumes
the hold and posts the gross debit, merchant credit and any fee atomically.
The fee uses integer basis points rounded down. With a 600-paise capture
and a 250-basis-point fee, 585 goes to the merchant and 15 to the platform.
Refunds are linked compensating postings, capped by the captured gross
amount. The merchant must fund the refund and the platform retains its fee.
[Payments contract](../../docs/design/merchant-prerequisites.md) ·
[Authorization, fee and refund regressions](../../tests/integration/test_payments.py) ·
[[resources/integer-minor-units]]
