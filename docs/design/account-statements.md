# Account history and statements

[EXT-7](https://github.com/Jdsb06/SELab_project/issues/44) enables statement
reads with the `history` feature flag. The API offers two access paths.

- `GET /v1/merchant-accounts/{account_id}/statement` requires the account
  owner's active merchant credential and serves one account and currency.
- `GET /v1/wallets/{wallet_id}/transactions` requires the configured admin
  credential. Wallet history can include payments, so it is an extension
  beyond the frozen public core endpoints.

Both return a page of committed transaction summaries, signed changes and
running balances in integer minor units. The optional `from_date` and
`through_date` filters use inclusive UTC calendar dates. `kind` filters
transaction type. The response uses booking order, so entries posted at the
same timestamp have a stable order. Each item reflects the balance after that
booking, including earlier bookings excluded by the filters. The response
identifies the selected dates and currency even on an empty page.

The default page size is 50 and the maximum is 100. Continue with the returned
cursor and the same account and filters. Invalid, unknown or differently
scoped cursors receive 422. Newly appended records can appear on a later
page. Reads use one SQLite snapshot per request and mutate no records.
