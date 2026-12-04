# Financial Ledger — Human Brain Run Log

> **Purpose:** Record the work a human actually performed, the evidence they inspected, and the observed result of each brain skill or validation. This is an audit trail, **not** a checklist that automatically proves success.
>
> **Logging rule:** Separate *research/document editing* from *skill execution*. Do not record `PASS`, CI success, human approval, or a completed citation unless you observed it. Do not copy another person's work under your own name.

## 2026-12-04 — Ayush Patel (BT2024054) — Brain resource review

**Draft entry for Ayush to confirm.** Ayush Patel (BT2024054) reported reviewing all three resource notes and removed their draft banners in his working copy.

**Resources reviewed:**

- [[resources/local-setup-health]] explains how to start the local service and what a successful health check verifies.
- [[resources/integer-minor-units]] explains why the ledger keeps exact paise and cents alongside the currency.
- [[resources/wallet-seed-funding]] explains why wallets start at zero and how the CLI funds an unused wallet in a disposable ledger.

**Review record:** The [[index]] attributes the review to Ayush. [PR #101](https://github.com/Jdsb06/SELab_project/pull/101) contains the notes and ADR links. Ayush can add the source sections he personally checked and any commands he ran when confirming this entry. Independent peer review is pending.

**Project sources used during draft preparation:** `README.md` and `tests/integration/test_health.py`; SRS v1.1 §2.7, ADR 0003, `app/domain/ledger.py`, `frontend/src/money.ts`, and money tests; SRS v1.1 §§3.3 and 4.1, `docs/api/contract.md`, `app/cli.py`, seed/e2e tests, and the Stage 4 results report.

**Preflight commands run by Codex:**

```sh
.venv/bin/python skills/brain-ingest/scripts/run.py --source 'README.md: local setup and health verification'
.venv/bin/python skills/brain-ingest/scripts/run.py --source 'docs/adr/0003-minor-units.md: integer paise and cents'
.venv/bin/python skills/brain-ingest/scripts/run.py --source 'docs/api/contract.md: wallet creation and demo seed funding'
```

**Observed result:** All three commands printed `PASS preflight; human source review, vault edits, links and log still required`. These commands were run by Codex during draft preparation. Ayush’s reported work for this entry is his review of the notes.

## 2026-12-04 — Ayush Patel (BT2024054) — Engineering and Brain contributions

GitHub records 14 merged PRs opened under my account, `Ayush-patel9`. Here are the main changes and where a reviewer can verify them.

### Project setup and quality checks

- I opened the service scaffold and local quality gate PRs, then added the numbered commit help workflow and validators for the project skills and Brain vault. The help generator and vault validator commits are `fd1d307` and `5c84644`. [Scaffold #46](https://github.com/Jdsb06/SELab_project/pull/46) · [Local checks #47](https://github.com/Jdsb06/SELab_project/pull/47) · [Commit help #48](https://github.com/Jdsb06/SELab_project/pull/48) · [Vault validators #49](https://github.com/Jdsb06/SELab_project/pull/49)
- I opened the PRs for push and PR checks, security automation and review templates, release artifact automation, and Stage 1 requirements. The CI gate and release workflow commits are `4e82890` and `6fa492e`. [CI #50](https://github.com/Jdsb06/SELab_project/pull/50) · [Security and review #51](https://github.com/Jdsb06/SELab_project/pull/51) · [Release automation #52](https://github.com/Jdsb06/SELab_project/pull/52) · [Stage 1 #53](https://github.com/Jdsb06/SELab_project/pull/53)
- My Python bootstrap fix upgraded pip and closed the tracked issue. The fix is `9f54fa5`. [Issue #54](https://github.com/Jdsb06/SELab_project/issues/54) · [Merged PR #55](https://github.com/Jdsb06/SELab_project/pull/55)

### Operator guides, release evidence, and dashboard

- I opened the Day 5 handoff and the operator guide PR. The guides cover checking a fresh clone, backing up and restoring SQLite, retrying keyed requests, looking up API errors, and checking the release tag. The backup and retry commits are `0d2b20a` and `4783ade`. [Day 5 #69](https://github.com/Jdsb06/SELab_project/pull/69) · [Operator guides #97](https://github.com/Jdsb06/SELab_project/pull/97)
- I opened the release evidence PR, which records the tested commit, hosted CI, the image scan findings, and the items still awaiting team review. The report commit is `edbd050`. [Release evidence #98](https://github.com/Jdsb06/SELab_project/pull/98)
- I opened the dashboard PR covering theme and keyboard access improvements. The change is `529740d`. [Dashboard #100](https://github.com/Jdsb06/SELab_project/pull/100)

### Brain review and what I can explain

I reviewed the three resource notes. The setup note explains what the health endpoint checks. The money note explains why the ledger keeps integer paise or cents together with the currency. The seed note traces a zero balance wallet through the demo CLI and explains why an unused wallet can only be seeded once. [[resources/local-setup-health]] · [[resources/integer-minor-units]] · [[resources/wallet-seed-funding]]

The Brain PR links the notes to requirements, tests, and ADRs. Dayal Gupta approved it, and GitHub records the merge as `0ed8540`. [Brain review #101](https://github.com/Jdsb06/SELab_project/pull/101)

## 2026-11-24 — Jdsb06 — SQLite concurrency research (documentation)

**Activity type:** Human research and note editing — **not yet a recorded script execution**.

**Research note:** [[resources/sqlite-concurrency]]

**Requirement:** FR-3 (concurrent wallet writes), with NFR-2 (rollback and nonnegative balances).

**Primary sources listed in the research note:**

- https://www.sqlite.org/lang_transaction.html
- https://www.sqlite.org/wal.html
- https://www.sqlite.org/isolation.html

**Work visible in the current note:**

- Explained SQLite's one-writer limit, WAL, and `BEGIN IMMEDIATE`.
- Wrote a competing-withdrawals example: two requests for ₹500 from a wallet containing ₹800; only one should succeed.
- Listed limitations and *planned* Day 3 concurrency, rollback and idempotency tests.
- Added links to [FR-3](https://github.com/Jdsb06/SELab_project/issues/3), [TQ-2](https://github.com/Jdsb06/SELab_project/issues/18), and [TQ-4](https://github.com/Jdsb06/SELab_project/issues/20), plus related design documentation.

**What has not been established in this entry:**

- No `brain-ingest`, `brain-refine`, or `brain-query` command output is recorded yet.
- No strict-validator PASS, Day 3 concurrency test PASS, hosted CI PASS, or peer approval is claimed.
- The initial draft needed a source trail for transfer idempotency.
- Confirm ADR 0002 cites this note after a human review of the relevant sources and design.

**Next action:** Run the brain skills below, complete their human steps, then add separate dated run entries with the *actual* outcomes.

---

## 2026-11-24 — Jdsb06 — SQLite brain skill runs

I ran these from the project checkout on `docs/jdsb06-stage2-evidence` using Python 3.12.13. The run results below come from my terminal transcript. The follow-up review and sample explanation were drafted with Codex and are ready for my review.

### brain-ingest — connect the SQLite source to FR-3

```bash
~/miniconda3/envs/shap/bin/python3.12 skills/brain-ingest/scripts/run.py --source "https://www.sqlite.org/lang_transaction.html"
```

The script printed `PASS preflight`. The follow-up review checked sections 2.1 and 2.2 of SQLite’s transaction documentation against my existing note, [[resources/sqlite-concurrency]]. The note already records the source and explains how taking the write transaction before checking funds supports FR-3 (concurrent wallet writes) and NFR-2 (rollback and nonnegative balances). ADR 0002 already links back to that note. I’ll keep the evidence in the existing note so there’s one place to find the example and the reasoning. [SQLite transaction documentation](https://www.sqlite.org/lang_transaction.html#deferred_immediate_and_exclusive_transactions) · [ADR 0002](../docs/adr/0002-sqlite-wal.md)

### brain-refine — check where the evidence lives

```bash
~/miniconda3/envs/shap/bin/python3.12 skills/brain-refine/scripts/run.py
```

The script printed `PASS preflight` and listed no duplicate candidates. The follow-up review checked the PARA folders, note titles and topics, source fields, and links from [[index]] and ADR 0002. SQLite concurrency belongs in `resources/` because the same reasoning applies to more than one ledger operation. The working copy included a draft for transfer idempotency. The committed SQLite note links to ADR 0004 and the FR-2 issue until that draft has been researched. This check found no notes to move or merge and no links to repair. The run log is the only file updated here.

### brain-query — why use `BEGIN IMMEDIATE` for a transfer?

```bash
~/miniconda3/envs/shap/bin/python3.12 skills/brain-query/scripts/run.py --query "BEGIN IMMEDIATE"
```

My search returned the index, the log, and the SQLite concurrency note. I’d use the note’s competing-withdrawals example to explain the decision.

> If two ₹500 transfers arrive when a wallet has ₹800, I want each transfer to get SQLite’s write slot before it checks the balance. With `BEGIN IMMEDIATE`, the first transfer can check the ₹800 and commit its debit and credit together. If the second transfer gets the write slot after that commit, it sees ₹300 and the app rejects it for insufficient funds. SQLite still allows only one writer per database in WAL mode, so a busy writer can make `BEGIN IMMEDIATE` return `SQLITE_BUSY`. The app still has to handle that case, roll back incomplete work, and use an idempotency key to keep a retried request from moving money twice. [[resources/sqlite-concurrency]]

The open question is how the ledger behaves when it actually hits the busy timeout or a request gets retried. The two-withdrawal, rollback, and idempotency tests are the next evidence to check. [SQLite WAL concurrency](https://www.sqlite.org/wal.html#concurrency) · [SQLite isolation](https://www.sqlite.org/isolation.html)

**Strict validation** — The original terminal transcript shows `~/miniconda3/envs/shap/bin/python3.12 -m tools.validate_brain --strict` returning to the prompt with no diagnostics. The post-edit run returned exit code `0` with no diagnostics.

---

## How to write the next run entry (reusable template)

Copy this section under a new dated heading **after** you perform the work. Replace every bracketed field with actual information; remove irrelevant lines.

### YYYY-MM-DD — GitHub username — Skill or activity name

- **Goal/question:** [The research question or reason for this run]
- **Requirement/issue:** [Exact requirement IDs and real GitHub issue URLs]
- **Command executed:** `[Exact terminal command]` (or `Not applicable — manual research`)
- **Environment:** [Operating system, Python version, Git branch / commit]
- **Notes inspected or changed:** [Actual vault-relative paths; add real wikilinks for existing notes]
- **Primary sources checked:** [Exact URLs or document locations you opened]
- **Human work:** [What you read, concluded, reorganized, corrected or wrote yourself]
- **Query answer, if applicable:** [Your brief answer, supported by the real notes and sources]
- **Uncertainty/conflicts:** [Remaining gaps, contradictory evidence or `None identified`]
- **Validation:** [Exact command and observed PASS/FAIL, or `Not run`]
- **Evidence:** [PR URL, issue URL, commit SHA, or saved result, if available]
- **Review:** [Actual reviewer and review URL, or `Not requested yet`]
- **Next action:** [What is still required]

### Example of the difference between script output and human completion

- **Preflight executed:** The script returned `PASS`. This only proves the checked prerequisites passed.
- **Human work completed:** Record the actual documents you read, changes you made, questions you answered and sources you verified.
- **Validation executed:** Record the exact strict-validator result, separately from the human conclusion.
- **PR reviewed:** Record the real teammate approval only after it occurs.

---

## Stage 2 evidence still to be logged

The following are **tracking reminders**, not completed runs:

- [ ] Review the brain-ingest, brain-refine, and brain-query entries above and add my own notes where needed.
- [ ] Review [[projects/stage-2-review]] and [[projects/day-2-ai-session]], then record human sign-off and PR review.
- [ ] Have a teammate review the four skill citations and their supporting evidence.
- [ ] Link real PR/review/CI evidence in Stage 2 results and the R10 report.

**Maintenance rule:** Append new dated entries instead of overwriting earlier results. If something previously recorded was wrong, add a clearly dated correction explaining the change.

## 2026-11-24 — Stage 2 review and AI-session drafts

Codex drafted [[projects/stage-2-review]] from Dayal’s design and the Stage 2 test report, then documented this conversation in [[projects/day-2-ai-session]]. Both are linked from [[index]]. The drafts record the commands I ran and still need my review.

On Python 3.12.13, Codex ran `python -m pytest -p no:cacheprovider -q tests/providers/test_sqlite.py` and all 68 tests passed. Strict brain validation exited 0 after the new notes were linked. Strict skill validation exited 1 because four skill citations are still pending.

## 2026-11-24 — Evidence commit preparation

Codex linked the three brain skills to the run evidence above and local-check to the Stage 2 verification summary. Both strict validators passed on the selected files. The transfer-idempotency and release-evidence drafts are still local research work. The stage review and AI-session note await teammate review.

## 2026-11-24 — Jdsb06 — Day 3 human verification

I ran these commands in the `feat/jdsb06-day3-completion` worktree and shared the terminal output:

```sh
.venv/bin/python skills/simulate-transfer/scripts/run.py
.venv/bin/python skills/local-check/scripts/run.py
```

- **simulate-transfer:** Passed wallet creation, seed funding, transfer, exact replay, concurrent transfers, and reconciliation. Final balances were 550 and 450 paise. Reconciliation counted four transactions and found 1,450 paise on each side.
- **local-check:** Built the wheel and passed 184 tests in 6.77 seconds with one Starlette TestClient deprecation warning. Server startup and the authenticated empty-ledger reconciliation fetch passed.
- **Teach-back:** I explained the SQLite write lock, saved-response replay and rollback, the Docker database path fix, and what Kanav should show in the reversal and reconciliation demo. Codex organized my explanation into [[projects/day-3-ai-session]] and [[projects/stage-3-review]]. Both notes are linked from [[index]].
- **Hosted evidence:** The container startup and wallet write/read smoke are recorded in the [Day 3 closeout CI run](https://github.com/Jdsb06/SELab_project/actions/runs/45455439742).
- **Note validation:** Codex ran both strict validators after adding the notes and links. Both exited 0.

## 2026-11-29 — Day 3 research follow-up

Jdsb06 supplied the two research drafts. Codex checked the sources and project evidence, updated the index and backlinks, and ran these commands on Python 3.12.

```sh
python skills/brain-ingest/scripts/run.py --source "AWS Well-Architected REL04-BP04"
python skills/brain-ingest/scripts/run.py --source "GitHub Docs: About protected branches"
python skills/brain-refine/scripts/run.py
python skills/brain-query/scripts/run.py --query "same key and a different amount"
python skills/brain-query/scripts/run.py --query "Protected Branches and Release Evidence"
python -m tools.validate_brain --strict
python -m tools.validate_skills --strict
python -m pytest -q -p no:cacheprovider tests/e2e/test_wallet_workflows.py tests/integration/test_atomic_transfer.py tests/integration/test_concurrency.py
```

- Both ingest preflights and the refine preflight passed. The two queries found the matching section in [[resources/transfer-idempotency]] and the title in [[resources/protected-branches-release-evidence]]. Both strict validators exited 0 after the links were added.
- The replay, rollback, and concurrency test files passed all 16 tests after the dependencies were installed in the temporary checkout. Pytest reported one Starlette `TestClient` deprecation warning.
- The transfer note now covers what happens when SQLite's write-lock wait expires. The API returns a retryable `503 database_busy` and the client can reuse the same key and transfer details. That case is distinct from `409 idempotency_conflict` for reusing a key with a different amount. [AWS retry guidance](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_prevent_interaction_failure_idempotent.html) · [MDN header reference](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Idempotency-Key) · [API error mapping](../app/main.py#L206) · [Lock timeout test](../tests/integration/test_atomic_transfer.py#L97)
- The Stage 3 review now links Kanav's approval and distinguishes the reviewed PR head, the merge commit, and the later smoke run. The release note uses #87 as its merge example. [GitHub branch protection documentation](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) · [Kanav's approval](https://github.com/Jdsb06/SELab_project/pull/64#pullrequestreview-6045140626) · [Days 1–6 closeout PR](https://github.com/Jdsb06/SELab_project/pull/87)

The preflights and validators cover the documented checks. I manually reviewed both research notes, their sources, and the vault links

## 2026-11-29 — Days 1–6 closeout session note

Jdsb06 provided a first-person account of how they finished the remaining Days 1–6 engineering work. Codex edited the account and checked it against PR #87 and the hosted results for the merge commit. The note is linked from [[index]]. [[projects/days-1-6-closeout-ai-session]]


## 2026-12-01 — Jdsb06 — Day 7 skill runs

Branch `chore/day7-review-ready`, commit `81b44b6`, project Python 3.12.

### simulate-transfer

Command: `.venv/bin/python skills/simulate-transfer/scripts/run.py`

Result: PASS. Replaying the transfer returned the same response and moved
money only once. After the concurrent transfers, the wallets held 550 and
450 paise. Reconciliation showed four transactions and equal debit and
credit totals of 1,450 paise.

### local-check

Command: `.venv/bin/python skills/local-check/scripts/run.py --dashboard`

Result: PASS. The wheel built, 387 Python tests passed, the dashboard built,
the server started, and both the empty-ledger reconciliation and dashboard
fetch passed. Pytest reported one Starlette deprecation warning.

### brain-ingest

Command: `.venv/bin/python skills/brain-ingest/scripts/run.py --source https://www.sqlite.org/lang_transaction.html`

Result: Preflight passed.  did source review and check for any missing thing, but everthing was in place , so note was not updated
like i checked the sqlite website , under the transaction thing , like why we have to use BEGIN IMMIDIATE , and also checked [[resources/sqlite-concurrency]].

### brain-refine

Command: `.venv/bin/python skills/brain-refine/scripts/run.py`

Result: Preflight passed. followed the link in `brain/index.md`, and all the links works as they should , nothing changed

### brain-query

Command: `.venv/bin/python skills/brain-query/scripts/run.py --query "BEGIN IMMEDIATE"`

Result: The query found matches, including [[resources/sqlite-concurrency]].

**My answer** -  The ledger uses `BEGIN IMMEDIATE` to get SQLite’s write slot
before it reads the wallet balance. If two ₹500 transfers try to spend from
a wallet with ₹800, the first can succeed and leave ₹300. When the second
gets its turn, it checks the updated balance and is rejected for insufficient
funds. [[resources/sqlite-concurrency]]

Strict validation: `tools.validate_brain --strict` and `tools.validate_skills --strict` both passed.
Peer review: Pending.

## 2026-12-04 — Stage 4 assisted runs for Kanav Kumar

The automated rerun used `105cec465606f8142507d1efbf78a809b756c742`. The live human run is pending.

- `.venv/bin/python skills/simulate-transfer/scripts/run.py` exited 0. Balances ended at 550 and 450 paise. Reconciliation found 1,450 paise on each side.
- `.venv/bin/python skills/local-check/scripts/run.py` exited 0. The wheel built, 388 tests passed, the server started, and empty-ledger reconciliation passed.
- `.venv/bin/python skills/brain-query/scripts/run.py --query 'BEGIN IMMEDIATE'` found [[resources/sqlite-concurrency]].
- `.venv/bin/python skills/brain-ingest/scripts/run.py --source 'Transfer rollback test and SQLite ABORT'` and `.venv/bin/python skills/brain-ingest/scripts/run.py --source 'ADR 0005, ADR 0006 and reversal regression tests'` both passed preflight. Kanav's source review remains pending.

[[resources/atomic-rollback-tests]] · [[resources/immutable-reversal-behavior]] · [[projects/stage-4-review]] · [[projects/day-4-ai-session]] · [Rerun evidence](https://github.com/Jdsb06/SELab_project/pull/102)
