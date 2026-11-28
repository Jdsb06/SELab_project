# Days 1–6 closeout and code review

28 November 2026 · Team Bhole Chature

The combined candidate is `feat/days-1-6-closeout`, based on Dayal’s dashboard
head `ac6cf93` and the reviewed Day 5 main baseline `f46785e`. The
`feat/core-release-closeout` candidate is based directly on main and contains
the two Day 4 carryover patches and the release version fix. GitHub showed 17 draft PRs with zero submitted reviews and 46 open
issues at the final refresh.

## What was completed

| Day | Repository evidence and closeout |
| --- | --- |
| 1 | Frozen SRS, governance, lint, hooks, CI, and PARA scaffolding exist. The submitted repository still needs the ten Stage 1 research notes and the Stage 1 review trail. |
| 2 | [#62](https://github.com/Jdsb06/SELab_project/pull/62) delivered the design, contract, migrations and validation. The Stage 2 review note exists. Distilled citations and team-authored research remain open. |
| 3 | [#61](https://github.com/Jdsb06/SELab_project/pull/61) and [#64](https://github.com/Jdsb06/SELab_project/pull/64) delivered the core ledger. The Stage 3 results, review and recorded AI session exist. |
| 4 | Reapplied the missing [#67](https://github.com/Jdsb06/SELab_project/pull/67) and [#68](https://github.com/Jdsb06/SELab_project/pull/68) changes. The core candidate now includes the 92% gate and image-based e2e job, including read-only access to the required test helpers. Resolved the release script’s version mismatch and ran the dry run. The live walkthrough, hosted image verification and tag are pending. |
| 5 | Reviewed and integrated the drafted merchant prerequisites locally. Implemented the simulated merchant skill and dashboard smoke option, ran generated reconciliation scenarios and a sampled mutation check, and produced dependency evidence. |
| 6 | Implemented payouts, webhook delivery and replay, account statements, and rate limits. Connected the dashboard to the APIs and added a real-browser extension workflow. The human acceptance and hosted checks follow on the reviewed revision. |

## Review of Dayal’s stack

The review inspected the published stack as dependent commits and exercised
the combined flows against disposable SQLite ledgers. Each row identifies
the review focus and the evidence or finding. GitHub approval remains with
an independent teammate.

| PR | Review |
| --- | --- |
| [#70](https://github.com/Jdsb06/SELab_project/pull/70) | Reviewed the hold-aware amendment, ledger boundary, and the existing webhook ADR. Documented the additive contracts before implementation. |
| [#71](https://github.com/Jdsb06/SELab_project/pull/71) | Checked local provisioning, digest-only persistence, rotation, revocation and merchant isolation. Found public transaction inspection exposed committed merchant postings. Restricted public inspection and reversal access to core types and added regressions. |
| [#72](https://github.com/Jdsb06/SELab_project/pull/72) | Checked single capture, active hold expiry, concurrent spending, and core spending after feature disable. The simulated payment contract authorizes a payer wallet ID within the local demo. |
| [#73](https://github.com/Jdsb06/SELab_project/pull/73) | Checked integer fee bounds, atomic accounting, and balanced capture with fees. The merchant simulation reconciles the fee with the expected balance. |
| [#74](https://github.com/Jdsb06/SELab_project/pull/74) | Checked cumulative and concurrent refund limits, exact replay, and retained-fee semantics. |
| [#75](https://github.com/Jdsb06/SELab_project/pull/75) | Reran real HTTP and restart acceptance. Updated the test so owner-scoped capture evidence and public API privacy are verified together. |
| [#76](https://github.com/Jdsb06/SELab_project/pull/76) | Checked prerequisite guide, dependencies and original review order. The stack depends on human approval and commit-specific hosted checks. |
| [#77](https://github.com/Jdsb06/SELab_project/pull/77) | Checked the EXT-9 amendment and ADR. The original draft flagged the missing APIs. The closeout implements and documents those contracts. Link the EXT-9 issue before closure. |
| [#78](https://github.com/Jdsb06/SELab_project/pull/78) | Checked the locked install, lint, TypeScript and bundle configuration. Added the release version to the package and lock metadata for CycloneDX generation. |
| [#79](https://github.com/Jdsb06/SELab_project/pull/79) | Checked credential handling, generated contract types, integer-safe responses and request error handling. Added types for payout, history, webhook and rate-limit responses. |
| [#80](https://github.com/Jdsb06/SELab_project/pull/80) | Found that the keyboard skip link changed the route hash. Fixed it to focus the current main region and covered it in the component suite. |
| [#81](https://github.com/Jdsb06/SELab_project/pull/81) | Checked wallet creation and inspection, CLI-only funding guidance and keyed transfer/replay/concurrency behavior. |
| [#82](https://github.com/Jdsb06/SELab_project/pull/82) | Reproduced a reversal control that remained active after editing the inspected ID. Restricted actions to the matching record and added running-balance history. |
| [#83](https://github.com/Jdsb06/SELab_project/pull/83) | Checked reconciliation failure handling and merchant panel operations. Replaced unavailable payout and webhook controls with documented API flows. |
| [#84](https://github.com/Jdsb06/SELab_project/pull/84) | Checked real browser coverage, accessibility and local fixtures. The corruption fixture now targets a single test wallet, and the new test runs payout, statement and webhook replay through the browser. |
| [#85](https://github.com/Jdsb06/SELab_project/pull/85) | Checked lint, type, coverage, contract drift, browser and Docker gates. The final candidate needs its own hosted runs, including the image runner restored from Day 4. |
| [#86](https://github.com/Jdsb06/SELab_project/pull/86) | Checked the dashboard guide and demo instructions. Updated activation, contracts and operator steps for the implemented panels. |

## Decisions and verification

- Payouts settle synchronously into a system settlement account and use the
  immutable transaction ID for inspection. Failed attempts roll back.
- Merchant statements require owner credentials. Wallet-history listing
  requires the admin credential because rows can contain merchant activity.
- Webhook integration uses the existing HTTPS and public-address rules from
  ADR 0010. The local integration uses an injected receiver. Operator delivery
  uses a separately started worker. The replay cycle keeps the original event ID.
- Extension request limits are process-local and use the client address. A
  rejected request leaves financial state unchanged.
- The core closeout passed 188 tests at 95.60% coverage. The candidate uses
  the existing 92% backend gate and the dashboard’s existing frontend gates.
- The combined candidate passed 253 Python tests at 94.10% coverage and 16
  frontend tests at 96.34% line and 85.93% branch coverage. Chromium and
  Firefox passed eight browser tests, including the new merchant flow.
  The dashboard smoke skill passed build, tests, launch, reconciliation and
  serving the bundle with its CSP. Both strict validators passed.
- The simulated core workflow reported final balances of 550 and 450 minor
  units with equal totals of 1450. The simulated merchant workflow reported
  exact replay and equal totals of 1825 after fee, refund and payout.
- The property test samples 24 balanced transfer schedules. In an isolated
  checkout, suppressing drift detection made the property test fail as intended.
- Python verification-environment and dashboard runtime dependency SBOMs were
  generated. Both dependency audits reported zero known vulnerabilities at
  the time of the run. The Docker daemon was unavailable, so the image build,
  smoke test, image scan and image SBOM use the hosted Docker job. It scans the
  exact image under test with the checksum-pinned Trivy binary and publishes
  the CycloneDX result for review.

## Human acceptance and issue closeout

1. Approve and integrate the merchant and dashboard dependency stacks in order,
   retargeting children to main as their parents land. Review the closeout
   patches with the same rule. Check the hosted CI results for the exact merged
   revision and investigate any skipped or missing required job.
2. Run the manual UI walkthrough with a disposable ledger. Record wallet and
   transfer behavior, reversal confirmation, reconciliation mismatch, merchant
   payments, payout replay, statement balance and delivery replay. Attach the
   evidence to the relevant PRs and create or link the EXT-9 tracking issue.
3. Add the missing Stage 1 research and review evidence, the Stage 4 review and
   AI-session material, and the Day 5/6 review and AI-session material. Each
   teammate authors their own notes and logs their skill runs. Link distilled
   notes to the ADR and skill sections beside each pending citation.
4. Perform the [Stage 4 walkthrough and release](https://github.com/Jdsb06/SELab_project/issues/59).
   Demonstrate FR-1–FR-5 with extensions disabled, run simulate-transfer,
   local-check and brain-query, and trace one note through its ADR, code and
   test. Attach the exact successful CI and release evidence before tagging.
5. Close verified issues with the merged PR and test or review evidence.
   [#1](https://github.com/Jdsb06/SELab_project/issues/1),
   [#2](https://github.com/Jdsb06/SELab_project/issues/2),
   [#4](https://github.com/Jdsb06/SELab_project/issues/4),
   [#58](https://github.com/Jdsb06/SELab_project/issues/58) and
   [#63](https://github.com/Jdsb06/SELab_project/issues/63) are core evidence
   reconciliation candidates. Keep unresolved human and release gates open.

The local closeout used AI to inspect commits, draft changes and tests, and
run verification. The team owns manual acceptance, independent review,
attributed vault material and the final release decision.
