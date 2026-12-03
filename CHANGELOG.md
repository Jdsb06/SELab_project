# Changelog

## v1.0.0

- Created INR and USD wallets backed by a persistent, double-entry SQLite ledger.
  Included disposable CLI funding, keyed transfers, linked reversals and admin
  reconciliation.
- Added optional merchant credentials, holds and captures, integer fees,
  refunds, simulated payouts, statements, signed webhooks and request limits.
- Added the optional merchant dashboard with a real backend and cross-browser
  acceptance checks.
- Restricted runtime SQLite sessions to ledger operations while keeping
  schema migrations on a trusted connection.
- Added traceability, stateful accounting, crash recovery, workload, coverage,
  mutation, performance and release checks.
