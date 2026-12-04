# Day7 webhook recipient

```text
docs/reports/day-7-r10.md                  |  9 +++++++++
 docs/testing/day-7-api-security.md         |  2 +-
 docs/testing/final-requirement-coverage.md |  4 ++--
 docs/testing/test-report.md                | 24 ++++++++++++++++++++----
 tests/integration/test_webhook_closeout.py | 24 ++++++++++++++++++++----
 5 files changed, 52 insertions(+), 11 deletions(-)
```

## 1. What changed

Extend the webhook integration test and update its security and release evidence.

## 2. Why

Verify the documented recipient checks for EXT-6 before release review.

## 3. How it works

Feed the worker's actual bytes and headers into the disposable receiver's signature and time-window checks. Verify both boundaries and changed signed data.

## 4. How it was verified

The full make check run passed with 387 backend tests, 17 frontend tests and 92.52% overall branch coverage. Traceability and both strict validators passed.

## 5. Risks, edge cases, and what could break

The assertions exercise the project fixture and use its documented 300-second window. Actual merchant receivers remain responsible for their own verification.

## 6. Rollback / how to revert safely

Revert this test and evidence commit together to restore the previous integration assertion.

## 7. Traceability row

EXT-6 and NFR-3. [Webhook issue #43](https://github.com/Jdsb06/SELab_project/issues/43). See ../../tests/integration/test_webhook_closeout.py and local-check. PENDING-HUMAN: Record independent review.

## 8. Suggested owner and Conventional Commit message

Suggested owner B. `test(webhooks): verify recipient signature and freshness`.
