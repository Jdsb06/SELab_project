# Day 7 API security evidence

This checklist uses the [OWASP API Security Top 10 (2023)](https://api-security.owasp.org/editions/2023/en/0x11-t10/).
Coverage is scoped to the disposable demo and the published application contract.

| Risk | Evidence and scope |
| --- | --- |
| API1 Object authorization | [Merchant credential and ownership suite](../../tests/integration/test_merchants.py) and [merchant closeout](../../tests/integration/test_merchant_closeout.py). |
| API2 Authentication | [Admin key gating and primitive selection](../../tests/security/test_day7_boundaries.py), plus [credential rotation and revocation](../../tests/integration/test_merchants.py). The test verifies use of the comparison primitive. Runtime side-channel measurements remain unverified. |
| API3 Property authorization | [Strict API validation](../../tests/security/test_core_api.py) and [merchant response scope](../../tests/integration/test_merchants.py). |
| API4 Resource consumption | [Documented rate-limit boundaries](../../tests/integration/test_merchant_closeout.py). Distributed rate enforcement remains outside the local demonstration. |
| API5 Function authorization | [Admin and disabled module checks](../../tests/integration/test_contract.py) and [wallet history/admin and payout scoping](../../tests/integration/test_merchant_closeout.py). |
| API6 Sensitive business flows | [Authorization, capture and refunds](../../tests/integration/test_payments.py), plus [idempotency and reversal matrix](../../tests/integration/test_day7_matrices.py). |
| API7 Server-side request forgery | [HTTPS transport policy checks](../../tests/unit/test_webhook_transport.py). |
| API8 Configuration | [Default-off dashboard and security headers](../../tests/integration/test_dashboard.py), plus [structured log redaction](../../tests/security/test_day7_boundaries.py). |
| API9 Inventory | [OpenAPI validation and route equality](../../tests/integration/test_contract.py). |
| API10 External API consumption | [Webhook signature and retry integration](../../tests/integration/test_webhook_closeout.py) and [delivery lease recovery](../../tests/integration/test_day7_recovery.py). The disposable receiver accepted the emitted signature, rejected changed bodies and timestamps, and enforced the inclusive 300-second freshness window. |

The workflow scans reachable Git refs using the checksum-pinned Gitleaks binary
with redacted output. Automated API fuzzing, container scanning with ZAP and
brute-force checks have no Day 7 run evidence.
