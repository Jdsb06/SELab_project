# Merchant webhook delivery

[EXT-6](https://github.com/Jdsb06/SELab_project/issues/43) implements the
transactional delivery policy in [ADR 0010](../adr/0010-webhook-outbox.md).
Enable `merchants,webhooks` and the financial features that generate the desired
events. The extension is disabled by default.

1. Provision the merchant and configure a random, high-entropy signing
   secret in the application and worker environments under
   `LEDGER_WEBHOOK_SECRET_<UPPERCASE_MERCHANT_ID>`. The API associates the
   secret reference with the authenticated merchant.
2. Register an HTTPS endpoint on port 443 with
   `POST /v1/webhook-endpoints` and a merchant credential and idempotency key.
   Disable it through `DELETE /v1/webhook-endpoints/{id}`.
3. Run `python -m app.webhook_worker` against the same ledger. Use
   `--once` to process at most one due delivery. Each committed financial
   operation with a merchant posting inserts a stable event and one delivery
   per enabled subscription in the same ledger transaction.

The worker claims a ten-second lease before network I/O. It signs
`unix_timestamp.raw_body` using HMAC-SHA256 and sends the timestamp, event ID
and signature in the `X-Webhook-Timestamp`, `X-Webhook-Id` and
`X-Webhook-Signature` headers. The signature uses the `v1=hex` format. A receiver should reject timestamps outside a
300-second window, compare signatures in constant time and deduplicate the
event ID. The HTTPS transport checks every DNS answer and connects to an
approved public IP with the registered hostname for TLS verification. It
follows no redirects and limits the request and payload sizes. Localhost
demonstrations use an injected test receiver.

Merchant-scoped `GET /v1/events`, `GET /v1/webhook-deliveries` and
`GET /v1/webhook-deliveries/{id}` provide bounded event and delivery
metadata. Delivery detail includes the 100 most recent attempts.
`POST /v1/webhook-deliveries/{id}/replay` on an enabled, terminal delivery
starts a new cycle with the same delivery and event ID. It retains previous
attempts. Duplicate requests with the same merchant idempotency key replay
the original result. Pending and active deliveries already have a scheduled
cycle and return 409. A worker retries after 1, 2, 4, 8 and 16 seconds, then
marks the delivery dead. HTTP 2xx marks a delivery complete.
