# Stage 3 verification results

The Stage 3 closeout implements the remaining SRS v1.1 release workflows after
[PR #61](https://github.com/Jdsb06/SELab_project/pull/61). The local environment
was Ubuntu 26.04.1 x86_64 with Python 3.12.13, pip 26.3, and SQLite 3.51.2.

## Regression and acceptance results

| Check | Observed result |
| --- | --- |
| `make check` | Ruff, the AST money gate, strict mypy and 184 tests passed. Overall coverage was **95.65%**. |
| Changed executable code | **97.21%** line-and-branch coverage against the starting main commit, `af36960`. Covered 318 of 326 changed statements and 65 of 68 branch arcs. |
| Full HTTP curl walkthrough | Created two wallets, seeded 1000 paise, transferred 250, replayed both transfer and reversal exactly, read the original and reversal link, then reconciled final balances of 1000 and 0. Three transactions with 1500 paise on each side. |
| FR-4 regression | The original lookup returned 501 in the red test. The new tests verify lookup, unique and same-key races, partly spent seed rejection and recovery, and rollback before event and key completion. |
| FR-5 regression | The funded-ledger red test observed an empty report. The implementation passes reconciliation of seed, transfer and reversal, zero-entry wallets, deliberate drift, wrong-currency and orphan postings, totals beyond one int64, and a redacted 500 on scan failure. |
| NFR-1 workload | All eight WAL workloads passed. Five of eight competing debits were affordable. The same-key workload had one effect in both modes. [Measured rerun](results/concurrency-day3-closeout-2026-11-24.md) |
| OpenAPI and packaging | Frozen schema equals the generated FastAPI schema. Wheel build and local smoke passed. |
| Strict brain and skill validators | Both passed. |
| Docker smoke | The [first main run](https://github.com/Jdsb06/SELab_project/actions/runs/45450945343) exposed the unwritable path. The extended smoke is retained on the closeout branch and runs in hosted CI. [Defect log](defect-log.md) |

One upstream Starlette test-client deprecation warning was present. Local
Docker verification could not run because the Docker daemon was unavailable.
The [Day 3 closeout PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fjdsb06-day3-completion)
records the hosted result separately.

## Skill evaluation

| Skill | Automated evidence | Observed local procedure |
| --- | --- | --- |
| simulate-transfer | [Pass and reconciliation-mismatch cases](../../tests/integration/test_simulate_transfer.py) | Live runner passed all six steps and exited 0. |
| local-check | [Failure and cleanup cases](../../tests/unit/test_local_check.py) | Build, 184 tests, server readiness and authenticated empty-ledger reconciliation passed. |
| brain-ingest | [Read-only preflight tests](../../tests/unit/test_brain_workflow.py) | SQLite transaction documentation preflight passed. |
| brain-refine | [Duplicate and invalid-link cases](../../tests/unit/test_brain_workflow.py) | Vault preflight passed. |
| brain-query | [Match and no-match cases](../../tests/unit/test_brain_workflow.py) | Query for `BEGIN IMMEDIATE` returned the SQLite concurrency note and its navigation references. |

Actual `simulate-transfer` output

```text
PASS wallets: two distinct INR wallets at zero
PASS seed: sender=1000 recipient=0
PASS transfer: sender=800 recipient=200
PASS replay: identical response and one financial effect
PASS concurrent: sender=550 recipient=450 total=1000
PASS reconciliation: four transactions, debits=credits=1450 minor units
PASS simulate-transfer
```

## Human verification and submission

Use the closeout branch with its Python 3.12 development environment. To
personally reproduce the principal checks, run from the repository root:

```sh
.venv/bin/python skills/simulate-transfer/scripts/run.py
.venv/bin/python skills/local-check/scripts/run.py
.venv/bin/python -m tools.validate_brain --strict
.venv/bin/python -m tools.validate_skills --strict
```

1. In `brain/projects/day-3-ai-session.md` use `type: ai-session`. Describe
   which code, tests and reports Codex drafted, your own checks and conclusions,
   and any changes you made. Include the Day 3 PR and this results file as sources.
2. In `brain/projects/stage-3-review.md` use `type: stage-review`. Record the
   reviewer and PR, what the Docker failure showed, how the remediation was
   verified, the FR-1 through FR-5 outcomes, and the Day 4 handoff. Record only
   actual approval and CI links. Suggested requirements are `SB-2`, `TQ-3`, and `TQ-7`.
3. Add both links to `brain/index.md` and record your observed skill commands and
   outcomes in `brain/log.md`. Include the required frontmatter fields
   `title`, `type`, `created`, `requirements`, and `sources`. Run both strict validators.
4. Ask one teammate to review the PR and choose **Approve** after reading the diff.
   Use **Create a merge commit** after the checks pass. Confirm the subsequent
   `main` run, add links to the completed issues, and close them once accepted.
5. Prepare to explain the writer lock, canonical payload hash, key claim, rollback,
   and exact replay from request to commit. Kanav leads the release walkthrough
   after these gates. [Issue #59](https://github.com/Jdsb06/SELab_project/issues/59)
