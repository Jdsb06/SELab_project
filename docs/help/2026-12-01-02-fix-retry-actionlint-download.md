# Retry actionlint download

```text
.github/workflows/ci.yml | 4 +++-
 1 file changed, 3 insertions(+), 1 deletion(-)
```

## 1. What changed

Retry temporary failures when the lint job downloads the pinned actionlint archive.

## 2. Why

The Day 7 lint job stopped before reaching actionlint because its asset request returned HTTP 618.

## 3. How it works

Curl retries failed downloads with bounded connection and request timeouts. CI verifies the pinned SHA-256 before extracting and running the linter.

## 4. How it was verified

A loopback fixture returned HTTP 618 before a successful response and the configured curl options recovered. The real download matched the pinned checksum and actionlint passed.

## 5. Risks, edge cases, and what could break

Persistent download failures or a checksum mismatch still fail the lint job.

## 6. Rollback / how to revert safely

Revert through a reviewed follow-up if the download retry policy causes a regression.

## 7. Traceability row

TQ-5. [Day 7 lint run](https://github.com/Jdsb06/SELab_project/actions/runs/46632578136/job/142590658816) · [Day 7 PR #95](https://github.com/Jdsb06/SELab_project/pull/95).

## 8. Suggested owner and Conventional Commit message

Suggested owner A. `fix(ci): retry the pinned actionlint download`.
