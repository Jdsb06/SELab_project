# Stage 1 skill evaluation

| Skill | Case | Evidence | Outcome |
| --- | --- | --- | --- |
| SK-3 brain-ingest | Validate the checked-in skill contract against the provisional note schema | `python -m tools.validate_skills` | Structural check passes with a pending human citation |
| SK-3 brain-ingest | Validate clean and malformed fixture vaults, metadata, citations and links | `python -m pytest tests/unit/test_validators.py` | Automated cases exercise accepted and rejected input |
| SK-3 brain-ingest | Run the workflow with primary sources, at least ten human-written notes and a log entry | Human review, vault log, strict validation | Pending team run before Stage 1 submission |

PENDING-HUMAN: Record the first Stage 1 brain-ingest evaluation and link its source notes, vault log entry, PR and stage review.

## 4 December 2026 — Dayal ingest evidence draft

Codex executed two ingest preflights for Dayal Gupta (BT2024167), using SRS v1.1 §4.5 plus the reconciliation implementation/tests, and SRS §§6.1/6.3 plus the Brain schema/skill contracts. Both returned `PASS preflight; human source review, vault edits, links and log still required`. [Exact commands and attribution](../../brain/log.md#dayal-evidence--ingest-preflights)

The resulting sourced drafts are [reconciliation](../../brain/resources/reconciliation.md) and [PARA evidence conventions](../../brain/resources/para-evidence-conventions.md), linked from the index and relevant ADRs/skills. [Ayush's merged #101](https://github.com/Jdsb06/SELab_project/pull/101) supplies three existing reviewed resources. With Dayal's two drafts there are eight research files; this is not ten accepted human-authored notes. The strict structural validators passed, but author confirmation, independent peer review, Kanav's rollback/reversal notes and the human Stage 1 review remain outstanding under [#14](https://github.com/Jdsb06/SELab_project/issues/14), [#33](https://github.com/Jdsb06/SELab_project/issues/33) and [#34](https://github.com/Jdsb06/SELab_project/issues/34). The original pending team-run item above is not closed by these preflights.

## 5 December 2026 — Research review update

All ten assigned notes are now in the [Brain index](../../brain/index.md).
The team reported in-person sign-off on Kanav's rollback and reversal
notes and Dayal's reconciliation and PARA notes. The
[vault log](../../brain/log.md#2026-12-05--team-research-review-and-adr-citations)
records the review status. The [Stage 1 review](../../brain/projects/stage-1-review.md)
covers the findings under [#14](https://github.com/Jdsb06/SELab_project/issues/14)
and [#33](https://github.com/Jdsb06/SELab_project/issues/33).

## Closeout ingest check

On `b4cd02e`, all ten commands passed using the form
`.venv/bin/python skills/brain-ingest/scripts/run.py --source '<source label>'`.
Both strict validators passed too. The results were recorded in
[PR #109](https://github.com/Jdsb06/SELab_project/pull/109).

| Topic | Source label |
| --- | --- |
| Setup and health | `README.md — local setup and health` |
| Integer money | `docs/adr/0003-minor-units.md — integer money` |
| Wallet and seed | `docs/api/contract.md — wallet and seed funding` |
| SQLite concurrency | `app/providers/sqlite/__init__.py — SQLite concurrency` |
| Transfer retries | `tests/e2e/test_wallet_workflows.py — transfer idempotency` |
| Protected branches | `CONTRIBUTING.md — protected branches and release evidence` |
| Atomic rollback | `tests/integration/test_atomic_transfer.py — atomic rollback` |
| Reversal | `tests/integration/test_reversals.py — reversal` |
| Reconciliation | `app/application/reconciliation.py — reconciliation` |
| PARA conventions | `tools/brain_schema.yaml — PARA conventions` |

The preflights verify the vault and its links. The source-review record
in the [vault log](../../brain/log.md) credits the people who reviewed
the notes.
