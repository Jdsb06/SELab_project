# Final requirement coverage

Done indicates verified engineering evidence in the local candidate. Partial
indicates a remaining acceptance or CI gate. Human-owned indicates a required
action assigned to the team. The [traceability matrix](../traceability.md)
links individual requirements to issues, tests, skills and available notes.

| ID | State | Evidence or remaining action |
| --- | --- | --- |
| FR-1 | Done | Wallet ownership, currency, zero state and tracked opening funds. |
| FR-2 | Done | Key matrix, exact replay, conflicts, rollback and restart. |
| FR-3 | Done | Hot-wallet process stress, concurrent credits and debits, and reconciliation. |
| FR-4 | Done | Reversal matrix, runtime immutability and retained history. |
| FR-5 | Done | Consistent reconciliation, mismatch reporting and no false pass on errors. |
| NFR-1 | Done | Bounded process workload, durations, timeouts, throughput and endpoint p95. |
| NFR-2 | Done | Write faults, crash rollback, nonnegative wallets and int64 limits. |
| NFR-3 | Partial | Defensive API, redaction, secret scan and local webhook recipient checks passed. Automated scan evidence is incomplete. |
| NFR-4 | Done | Process recovery, restart replay and restoration from a SQLite backup. |
| NFR-5 | Done | Provider interfaces, disposable storage and runtime versus migration privileges. |
| NFR-6 | Done | Clean-clone and dashboard local-check evidence in the test report. |
| SK-1 | Done | Core and simulated merchant runs, plus negative fixture evaluation. |
| SK-2 | Done | Clean-clone dashboard local-check and failure-path tests. |
| SK-3 | Human-owned | Run brain-ingest, verify note counts and record execution in the vault. |
| SK-4 | Human-owned | Run brain-refine and record PARA and link-review decisions. |
| SK-5 | Human-owned | Run brain-query live and retain citations and uncertainty notes. |
| TQ-1 | Done | Canonical transfer fingerprint, exact money and accounting invariants. |
| TQ-2 | Done | Rollback across transfer, seed, reversal and capture. |
| TQ-3 | Done | Core HTTP acceptance and three real browser engines. |
| TQ-4 | Done | Negative request, business-rule and process-race tests. |
| TQ-5 | Done | Disposable file isolation is covered by [the CI isolation test](../../tests/integration/test_ci_isolation.py) and [hosted main CI](https://github.com/Jdsb06/SELab_project/actions/runs/47395641888). |
| TQ-6 | Done | Raw JSON and signed int64 edges, rounding sweep, and BigInt display. |
| TQ-7 | Partial | Product evaluations and Brain fixture preflight passed. Live Brain evaluations are human-owned. |
| TQ-8 | Done | Red-green evidence for D7-01 and retained regressions. |
| SE-1 | Done | Frozen SRS and additive EXT amendment audited against the matrix. |
| SE-2 | Done | Baseline architecture, UML/ER artifacts and existing diagram checks. |
| SE-3 | Partial | The ADRs link to distilled sources in the [Brain index](../../brain/index.md). Review the exact revised citations in the evidence PR. |
| SE-4 | Done | Development plan and proposed Day 7 ownership recorded. |
| SE-5 | Partial | The audited requirement rows have executable links. [Day 7 PR #95](https://github.com/Jdsb06/SELab_project/pull/95) and [EXT-9 #104](https://github.com/Jdsb06/SELab_project/issues/104) supply engineering links. Add the remaining reviewed Brain notes and live acceptance evidence. |
| SE-6 | Done | Provider-owned persistence, clock and outbound transport boundaries. |
| SE-7 | Done | User guides, checked-in OpenAPI and route equality. |
| SB-1 | Human-owned | Complete note, requirement, issue and PR links. |
| SB-2 | Partial | The [Stage 4 review](../../brain/projects/stage-4-review.md) covers the rehearsals. Record the live session and complete the Stage 1 review. |
| SB-3 | Partial | Distilled citations are linked. Keep final GitHub review evidence for the notes and citations. |
| SB-4 | Done | Root engineering and AI ownership rules exist. |
| SB-5 | Human-owned | Independently review vault changes in PRs. |
| SB-6 | Human-owned | Verify each member's attributed note commits. |
| EXT-1 | Done | Scoped credential storage, rotation, revocation and owner isolation. |
| EXT-2 | Done | Authorize, reserve, capture, rollback and replay. |
| EXT-3 | Done | Atomic fees, int64 bounds and 120,000 rate/amount cases. |
| EXT-4 | Done | Refund limits, immutable links, concurrency and replay. |
| EXT-5 | Done | Idempotent payout settlement and funds check. |
| EXT-6 | Done | Signed delivery, retry, stable IDs, crash recovery and the disposable receiver’s tamper and freshness checks passed. |
| EXT-7 | Done | Scoped statements, cursor and exact running balances. |
| EXT-8 | Done | Rate-limit boundaries, redacted logs and rejected-request accounting. |
| EXT-9 | Partial | [Hosted frontend and Compose checks](https://github.com/Jdsb06/SELab_project/actions/runs/47395641841) and [two browser rehearsals](dashboard-manual-acceptance.md) passed. Dayal's own walkthrough and approved HTTPS receiver evidence are pending under [#104](https://github.com/Jdsb06/SELab_project/issues/104). |
