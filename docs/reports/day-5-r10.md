# Day 5 release handoff

27 November 2026 · Team Bhole Chature

Day 5 is blocked on two decisions. This report records the verified core
baseline at `94c76d3` and the work remaining for v1.0.0.
[Baseline PR #66](https://github.com/Jdsb06/SELab_project/pull/66)

## Decisions for review

1. **Merchant baseline.** Identify the ref with working EXT-1 through EXT-4 or
   approve implementing them on prerequisite branches. Current `main` contains
   merchant DTOs and schema scaffolding. Payouts and merchant-scoped webhooks
   need working credentials and account ownership. The Stripe simulation also
   needs authorization, capture, fees, and refunds. The
   [SRS amendment](../srs/SRS-1.2-amendment.md) requires authorization holds,
   while the older [architecture draft](../design/architecture.md) omits them.
   [Credentials #38](https://github.com/Jdsb06/SELab_project/issues/38).
   [Payments #39](https://github.com/Jdsb06/SELab_project/issues/39).
   [Fees #40](https://github.com/Jdsb06/SELab_project/issues/40).
   [Refunds #41](https://github.com/Jdsb06/SELab_project/issues/41).
2. **Webhook demo policy.** Confirm whether to amend
   [ADR 0010](../adr/0010-webhook-outbox.md) to allow an explicitly configured,
   demo-only loopback receiver. The accepted ADR requires HTTPS and blocks
   private destinations. The Day 5 demo calls for a localhost receiver.
   [Webhooks #43](https://github.com/Jdsb06/SELab_project/issues/43)

## Baseline verification

| Command | Observed result |
| --- | --- |
| `make check` | 186 tests passed with 95.60% branch-aware coverage. Ruff and strict mypy passed. |
| `.venv/bin/python skills/simulate-transfer/scripts/run.py` | The opening 1,000 paise ended as 550 and 450. A keyed replay had one financial effect, two concurrent transfers committed, and reconciliation reported 1,450 paise on each side with no discrepancies. |
| `.venv/bin/python skills/local-check/scripts/run.py` | Wheel build, tests, local server startup, and authenticated read-only reconciliation passed. |
| `.venv/bin/python -m tools.validate_brain --strict` and `.venv/bin/python -m tools.validate_skills --strict` | Both exited successfully. |
| Hosted checks | [CI passed](https://github.com/Jdsb06/SELab_project/actions/runs/45875203159). [CodeQL was skipped](https://github.com/Jdsb06/SELab_project/actions/runs/45875203145). |

To reproduce the baseline, clone the repository, run
`git switch --detach 94c76d3` and `make setup`, then run the commands above.
The [existing defect log](../testing/defect-log.md) records the non-root SQLite
startup failure and its image-smoke regression, plus the reversal error-ordering
regression. Capture new test, workload, skill, and release evidence against the
actual Day 5 implementation revision.

## Commit and review

The documentation commit is `docs(release): record day five handoff`, with A as
the suggested owner. Its help file records verification, risks, rollback, and
traceability. The Day 5 code and release workflow dry run remain pending.

## Requirement coverage

| Requirements | Status | Evidence or remaining work |
| --- | --- | --- |
| FR-1–FR-5 | Done | Core acceptance tests and transfer simulation passed. |
| NFR-1–NFR-6 | Done | Measured concurrency, rollback and bounds tests, admin gating, restart persistence, provider isolation, and local verification support the core. |
| SK-1–SK-2 | Partial | Core skills passed. Stripe mode and local-check v2 are pending. |
| SK-3–SK-5 | Human-owned | The team runs vault workflows and records outcomes. |
| TQ-1–TQ-6 | Done | Baseline tests and push CI passed. |
| TQ-7–TQ-8 | Partial | Prior evaluations and regressions exist. Day 5 evidence is pending. |
| SE-1, SE-4, SE-6 | Done | Frozen SRS and amendment, development plan, and core provider interfaces exist. |
| SE-2, SE-3, SE-5, SE-7 | Partial | Final design, ADR citations, traceability, and API docs are pending. |
| SB-4 | Done | Root `AGENTS.md` is present. |
| SB-1–SB-3, SB-5–SB-6 | Human-owned | Vault navigation, notes, review, and authorship belong to the team. |
| EXT-1–EXT-4 | Partial | Contract and schema scaffolding exist. Runtime behavior is pending. |
| EXT-5–EXT-8 | Partial | Design exists. Implementation and acceptance evidence are pending. |

## Human TODOs

- Review and record the approved baseline and webhook policy. Confirm branch
  protection and required reviews. Link PRs to existing extension issues and
  open issues for Day 5 work without one.
- PENDING-HUMAN: Add a distilled note recording the approved merchant baseline,
  the authorization-hold decision, and the localhost webhook delivery policy.
- Run the skills personally and log results in `brain/log.md`. Author review
  and AI-session notes, resolve outstanding `PENDING-HUMAN` citations, and
  rerun both strict validators.
- Confirm commits from each member. Rehearse the Stage 4 demo twice, then push
  `v1.0.0` once the release dry run and required checks pass.

## Risks and next session

Without a confirmed merchant baseline, ownership and authorization cannot be
verified through the full payout and webhook flow. Release readiness also
depends on the final docs and OpenAPI, Stage 3 evidence, mutation testing,
reconciliation fuzzing, image scanning, SBOM generation, and a successful
release dry run. Start the next session from the approved baseline and review
the webhook decision before delivery work.
