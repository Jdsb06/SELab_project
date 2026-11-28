# Simulated payout settlement

[EXT-5](https://github.com/Jdsb06/SELab_project/issues/42) enables owner-scoped
payouts through `LEDGER_EXTENSIONS=merchants,payouts`. The default is disabled.

`POST /v1/payouts` accepts a merchant account, currency and positive integer
amount with a merchant credential and idempotency key. The server chooses a
single internal settlement account per currency. The simulated ledger posting
debits the merchant and credits settlement in one SQLite write transaction.
Its payout ID is the committed transaction ID. The returned state is
`SETTLED` because settlement is synchronous and entirely simulated.

The merchant, currency, availability and resulting balances are checked before
the commit. A rejected or interrupted operation rolls back the posting, newly
created settlement account, event and idempotency claim. Exact successful
replays return the stored 201 response. Changed payloads under the same
merchant key receive 409.

`GET /v1/payouts/{payout_id}` returns the settlement status and corresponding
entries to the same merchant. A missing record or another merchant's record
receives 404. The public transaction lookup is reserved for core transaction
types. The runtime uses the existing ledger provider and append-only postings.
