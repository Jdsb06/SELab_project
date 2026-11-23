---
name: local-check
description: Build, test, start and smoke-check the local ledger service for stage verification.
metadata:
  version: "1.0"
---

# local-check

Trigger: Build, test, start and smoke-check the local ledger service for stage verification.

1. Run scripts/run.py from this skill with the repository Python environment.
2. Require PASS for build, tests, server readiness and authenticated empty-state reconciliation.
3. Record the result in testing evidence; a human records the run in brain/log.md.

Expected output: PASS/FAIL per step with server process cleaned up.

Pass/fail: Every command and fetch must pass; any failure exits nonzero.

Brain citation: PENDING-HUMAN: Distill and cite evidence for local-check.

Use [the launcher](scripts/run.py) from the repository environment. Evaluate with
[the expected cases](evals/cases.yaml). Scripts never author brain notes or run logs.
