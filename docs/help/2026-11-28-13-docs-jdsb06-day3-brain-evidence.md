# Jdsb06 day3 brain evidence

```text
 brain/index.md                                     |  4 +-
 brain/log.md                                       | 22 +++++++++++
 brain/projects/stage-3-review.md                   |  3 +-
 .../protected-branches-release-evidence.md         | 36 +++++++++++++++++
 brain/resources/transfer-idempotency.md            | 46 ++++++++++++++++++++++
 docs/adr/0004-idempotency.md                       |  4 +-
 6 files changed, 110 insertions(+), 5 deletions(-)
```

## 1. What changed

Added Jdsb06's two research drafts, linked them from the vault index, and removed their matching backlog entries. ADR 0004 now cites the transfer note. The Stage 3 review links Kanav's approval, and the vault log records the Codex-run checks.

## 2. Why

FR-2 needs a clear explanation of exact replay, changed requests, and rollback. SE-3 and SB-3 require an ADR citation, while SE-5 and SB-5 call for traceable evidence and independent review. The release example records the #87 merge and its CI rather than presenting an example tag as an actual release.

## 3. How it works

Start in the vault index and open either research note. The transfer note links back to ADR 0004 and to replay, rollback, and concurrency tests. The Stage 3 review links directly to Kanav's approval and names the reviewed head separately from the merge and smoke-test commits.

## 4. How it was verified

Both `brain-ingest` preflights and the `brain-refine` preflight passed. Both `brain-query` commands returned the intended research notes. All 16 tests from the cited replay, rollback, and concurrency test files passed, with one `TestClient` deprecation warning. The [vault log](../../brain/log.md) records the commands and results. `python -m tools.validate_brain --strict`, `python -m tools.validate_skills --strict`, `python -m tools.check_help --staged`, and `git diff --cached --check` passed.

## 5. Risks, edge cases, and what could break

A competing transfer can exhaust SQLite's write-lock wait and receive a retryable `503 database_busy`. The `409 idempotency_conflict` case covers a reused key with different transfer details. Jdsb06's source review and an independent teammate review remain due. See the [Days 1–6 session note](../../brain/projects/days-1-6-closeout-ai-session.md) for the #87 follow-up.

## 6. Rollback / how to revert safely

Revert the documentation commit to restore the previous index, ADR reference, review, and log. The commit includes no migrations or configuration changes.

## 7. Traceability row

FR-2 → [issue #2](https://github.com/Jdsb06/SELab_project/issues/2) → [PR #61](https://github.com/Jdsb06/SELab_project/pull/61) → [transfer replay test](../../tests/e2e/test_wallet_workflows.py) → [simulate-transfer](../../skills/simulate-transfer/SKILL.md) → [Transfer Idempotency](../../brain/resources/transfer-idempotency.md).

SE-5 / SB-5 → [PR #64 approval](https://github.com/Jdsb06/SELab_project/pull/64#pullrequestreview-6045140626) and [PR #87](https://github.com/Jdsb06/SELab_project/pull/87) → [hosted smoke run](https://github.com/Jdsb06/SELab_project/actions/runs/45455439742) → [brain-refine](../../skills/brain-refine/SKILL.md) → [Protected Branches and Release Evidence](../../brain/resources/protected-branches-release-evidence.md).

## 8. Suggested owner and Conventional Commit message

Owner C (Jdsb06, original Day 3). Codex prepared the documentation and verification updates. `docs(brain): complete day three research evidence`
