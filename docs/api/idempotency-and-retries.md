# Idempotency and retries

Create one opaque `Idempotency-Key` per intended transfer, reversal, or keyed
merchant operation. Store that key alongside the operation and payload until
the outcome is known. Use a new key for each genuinely new operation, including
a second transfer with the same amount and wallets.

## Retry one operation

1. Keep the method, route, caller and payload the same. Send the original key
   even when a timeout prevents you from seeing the first response.
2. A successful replay returns the original status and JSON body, including
   transaction ID and timestamps. The HTTP request ID identifies the current
   attempt and can change. Successful keys survive a restart with the same
   database.
3. For `503 database_busy`, `409 in_flight`, or `429 rate_limited`, wait at least
   the number of seconds in `Retry-After`. Limit the total retry time and use
   backoff with jitter for concurrent clients. Treat a dropped response as
   uncertain and retry with the original key within the same limit.
4. Stop at `409 idempotency_conflict`. Compare the attempted payload, resource
   and stored key. Changing only the key can submit a second financial action.
   For validation, insufficient funds, or an invalid workflow state, resolve
   the domain error before starting any new action.

A request that failed before commit leaves no successful response to replay.
If a prior `in_flight` result persists beyond the retry budget, retain the key
and request IDs and ask the operator to investigate. An unkeyed wallet
creation has no deduplication guarantee. After an uncertain response, confirm
what was created before submitting another creation.

For request examples and response formats, see the
[API contract](contract.md). Run `simulate-transfer` to see a successful replay
and verify its single financial effect.
