---
title: Local Setup and Health Verification — Draft
type: research
created: 2026-12-04
requirements: [NFR-6, TQ-3]
sources:
  - "../../README.md#setup"
  - "../../README.md#verification"
  - "../../app/main.py#L211"
  - "../../tests/integration/test_health.py"
  - "../../docs/testing/stage-4-results.md"
---

# Local Setup and Health Verification

> **Draft for Ayush’s review.** This AI-assisted draft is not a human-authored or team-reviewed Brain note. Please check the wording and sources before submitting it.

## Research question

What is the smallest repeatable local check that confirms the service starts, and what does its health response actually establish?

## Decision and reasoning

For the documented local setup, install Python 3.12 and Make, run `make setup`, then start the API with `make run`. A successful `GET /health` returns `{"status":"ok"}`. The route is a lightweight liveness check: its handler returns a fixed response and does not inspect the database, so it should not be presented as proof that ledger reads or writes are healthy.

The integration tests confirm both sides of that distinction. A GET returns HTTP 200 and the status body; a POST is not supported and returns HTTP 405. To verify the ledger itself, use a fresh temporary database and run the documented wallet and seed workflow or the bounded `local-check` skill, then inspect the results separately.

## Practical check

```sh
make setup
make run
curl --fail --silent http://127.0.0.1:8000/health
```

Expected health body: `{"status":"ok"}`. Stop the server with Ctrl+C. This check does not exercise wallet persistence, seeding, or reconciliation.

## Project evidence and limits

- The Stage 4 report records a disposable local run where `/health` returned the expected body with extensions disabled. That is reported project evidence, not a claim that this draft’s author reran the walkthrough.
- `tests/integration/test_health.py` checks the response and read-only method behavior.
- For a broader clean-clone and ledger check, see the README verification section and `skills/local-check/`; keep its output distinct from this endpoint check.

## Related requirement and test

- [NFR-6 — clean-clone verification](https://github.com/Jdsb06/SELab_project/issues/11)
- [TQ-3 — core HTTP acceptance](https://github.com/Jdsb06/SELab_project/issues/19)
- [Health integration test](../../tests/integration/test_health.py)
- [Local-check skill](../../skills/local-check/SKILL.md)

## Review questions

- Confirm that NFR-6 and TQ-3 are the best requirement links for this note.
- Add the exact local command output and environment only if you personally rerun the check.
- After review, remove the draft label and link the reviewed note from the relevant ADR or skill.
