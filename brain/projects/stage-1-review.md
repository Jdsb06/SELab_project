---
title: Stage 1 Requirements Review
type: stage-review
created: 2026-12-05
requirements: [SE-1, SB-1, SB-2, SK-3, TQ-7]
sources:
  - "docs/srs/Financial_Ledger_SRS_2.pdf"
  - "docs/testing/stage-1-skill-evaluation.md"
  - "https://github.com/Jdsb06/SELab_project/pull/53"
  - "https://github.com/Jdsb06/SELab_project/pull/109"
---

# Stage 1 Requirements Review

Jashandeep Singh Bedi approved this record for the team on 5 December 2026.
The [Stage 1 requirements PR](https://github.com/Jdsb06/SELab_project/pull/53)
sets out the starting requirements and workflow. This review also includes
what the team found when it checked the evidence at closeout.

## What worked

The SRS gave us five concrete ledger behaviours to check, from creating
wallets to reconciling stored balances with the ledger. The Brain index now
contains all ten assigned research topics. All ten ingest preflights and
both strict validators passed on the [reviewed PR revision](https://github.com/Jdsb06/SELab_project/pull/109).
The SQLite concurrency note gives a clear example of how to connect the
requirement to the decision, application code and competing-debit test.
[Project SRS](../../docs/srs/Financial_Ledger_SRS_2.pdf) · [[index]] ·
[[resources/sqlite-concurrency]] · [Traceability](../../docs/traceability.md)

## What needed work

Four research notes needed clearer links to code and tests. Some ADRs had
only partial evidence. The team reported in-person source sign-off on
Kanav's rollback and reversal notes and Dayal's reconciliation and PARA
notes. Ayush's three reviews were already in the log. The preflight checked
the vault setup and links. The source-review record tells us who reviewed
the material. [[log]] · [Ingest evaluation](../../docs/testing/stage-1-skill-evaluation.md)

## What we would change

After adding a note, record the source, command, result and commit together.
Link that record from the ADR and ask a teammate to follow it to the test
while the decision is still fresh. That should make the evidence easier to
check at the next stage. [[resources/para-evidence-conventions]]
