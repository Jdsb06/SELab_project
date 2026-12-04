---
title: Immutable reversal behavior
type: research
created: 2026-12-04
requirements: [FR-4, TQ-2, TQ-4]
sources:
  - "docs/adr/0005-immutability.md"
  - "docs/adr/0006-reversals.md"
  - "app/application/ledger.py"
  - "tests/integration/test_reversals.py"
  - "tests/providers/test_day7_integrity.py"
  - "app/providers/sqlite/migrations/0001_initial.sql"
  - "app/providers/sqlite/__init__.py"
---

# Immutable reversal behavior

**Research owner: Kanav Kumar.** The team reported in-person source sign-off on 5 December 2026.

A reversal adds a new transaction linked to the original. If the first transfer debited the sender and credited the recipient by 250 paise, the reversal credits the sender and debits the recipient by the same amount. Both transactions remain visible in the audit trail. The original's `reversed_by` field is derived when the original is read. [ADR 0005](../../docs/adr/0005-immutability.md) · [ADR 0006](../../docs/adr/0006-reversals.md) · [Lookup](../../app/providers/sqlite/ledger.py#L69)

The service checks for an existing reversal while holding the database write transaction. SQLite also enforces a unique `reversal_of` link. An exact retry returns the saved response. A second request with a new key returns HTTP 409 `already_reversed`. [Service](../../app/application/ledger.py#L182) · [Database rule](../../app/providers/sqlite/migrations/0001_initial.sql#L20)

The reversal test checks that the original entries are preserved, that the reversal has opposite entries, and that the balances return to 1,000 and zero. The race test checks that simultaneous requests leave exactly one reversal transaction and one reversal event. [Reversal test](../../tests/integration/test_reversals.py#L36) · [Race test](../../tests/integration/test_reversals.py#L85) · [FR-4 #4](https://github.com/Jdsb06/SELab_project/issues/4)

## Which transactions can be reversed

The core reversal endpoint accepts a transfer or an opening seed. It checks
current funds for every affected wallet that would be debited. If the wallet
has spent part of its seed, a full reversal fails until its balance can cover
the amount. The rejection leaves the original transaction and balances
intact. Extension transactions follow their own correction rules.
[Reversal cases](../../tests/integration/test_reversals.py) ·
[Ledger service](../../app/application/ledger.py)

## How storage protects the history

SQLite triggers reject direct updates and deletes on committed transactions
and entries. Insert guards also reject replacement of existing rows. Normal
ledger connections restrict schema changes. Migrations and explicit
administrative operations use a separate boundary. The provider regressions
cover both the immutable rows and the runtime schema restriction.
[Schema](../../app/providers/sqlite/migrations/0001_initial.sql) ·
[Connection boundary](../../app/providers/sqlite/__init__.py) ·
[Integrity checks](../../tests/providers/test_day7_integrity.py)
