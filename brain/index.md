# Financial Ledger — Second Brain

> **Purpose:** This vault records the research, design reasoning, human reviews, and verification evidence behind the Financial Ledger and Digital Wallet API. It is the team's knowledge base, not a replacement for GitHub Issues, code, or test results.
>
> **Requirements baseline:** The SRS v1.1 submitted to LMS defines release 1.0. Proposed extension features must be labeled separately from that baseline.

## Start here

1. Read the relevant requirement in the final SRS (FR, NFR, SK, TQ, SE, or SB).
2. Open an existing research note below, or research the question and create a sourced note using **brain-ingest**.
3. Put new material in `inbox/` while working; move the distilled note into the appropriate PARA folder once reviewed.
4. Link the note to its requirement, GitHub issue, relevant ADR, and planned test wherever applicable.
5. Record **what you actually did** and the real validation result in [[log]].
6. Request a teammate's review through a GitHub PR before treating vault changes as team-approved evidence.

## Research notes

### Team research

- **Jashandeep Singh Bedi** — [[resources/sqlite-concurrency]],
  [[resources/transfer-idempotency]], and [[resources/protected-branches-release-evidence]].
- **Ayush Patel** — [[resources/local-setup-health]], [[resources/integer-minor-units]],
  and [[resources/wallet-seed-funding]]. The [review record](https://github.com/Jdsb06/SELab_project/pull/101)
  and [[log#2026-12-04 — Ayush Patel (BT2024054) — Brain resource review]] record Ayush's source review.
- **Kanav Kumar** — [[resources/atomic-rollback-tests]] and [[resources/immutable-reversal-behavior]].
  The team reported in-person source sign-off on 5 December.
- **Dayal Gupta** — [[resources/reconciliation]] and [[resources/para-evidence-conventions]].
  The team reported in-person source sign-off on 5 December.

### Sources for additional design decisions

- [[resources/api-problem-responses]] — response contract, redaction and retry behavior for ADR 0008.
- [[resources/merchant-extension-boundaries]] — extension activation, credentials, holds, fees and refunds for ADRs 0009 and 0011.
- [[resources/webhook-delivery-contract]] — transactional outbox and receiver expectations for ADR 0010.
- [[resources/dashboard-serving-and-state]] — dashboard serving and UI state for ADR 0013.

The ten assigned notes are present. The [[projects/stage-1-review]] links
the research index and the recorded ingest checks for [#14](https://github.com/Jdsb06/SELab_project/issues/14).
The [[log]] records the reported in-person review. GitHub PR review records
approval of the exact revised files.

## Projects — stage evidence

- [[projects/stage-1-review]] — requirements, research findings and what to improve for the next stage.

- [[projects/dayal-evidence-ai-session]] — Dayal Gupta (BT2024167): draft account of this Brain/ADR and dashboard evidence session; distinguishes Codex runs, Dayal's reported prior review and outstanding manual acceptance.

- [[projects/stage-2-review]] — Dayal’s design walkthrough, local evidence, and Day 3 handoff. Human sign-off is pending.
- [[projects/day-2-ai-session]] — What Codex contributed and which checks I ran myself.
- [[projects/stage-3-review]] — Core ledger verification, Docker fix, and Day 4 handoff.
- [[projects/day-3-ai-session]] — My local runs and what I learned about retries and Docker.
- [[projects/days-1-6-closeout-ai-session]] — Jdsb06’s work on PR #87, the checks recorded for the merge, and the follow-up items.

- [[projects/stage-4-review]] — rehearsal results and the pending live walkthrough record.
- [[projects/day-4-ai-session]] — scope and outcome of the assisted rehearsals.

## Engineering documents (outside this vault)

These are repository paths, not vault notes:

| Document | What to consult |
| --- | --- |
| `docs/design/architecture.md` | API → services → domain → provider → SQLite, flows and transaction boundaries |
| `docs/design/data-model.md` | Accounts, transactions, entries, keys, migrations and invariants |
| `docs/adr/` | Why significant design choices were made |
| `docs/design/dev-plan.md` | Milestones, issues, owners and risks |
| `docs/testing/test-plan.md` | Planned test coverage and evaluation procedure |
| `docs/testing/stage-2-results.md` | Actual reported verification evidence |
| `docs/reports/day-2-r10.md` | Day 2 handoff, status and remaining work |

**Example requirement trail (not yet proof of a passing test):**

- Requirement: [FR-3 — Concurrent wallet writes](https://github.com/Jdsb06/SELab_project/issues/3)
- Research: [[resources/sqlite-concurrency]]
- Design: `docs/adr/0002-sqlite-wal.md`
- Planned tests: [TQ-2 — Atomicity and rollback](https://github.com/Jdsb06/SELab_project/issues/18) and [TQ-4 — Negative and concurrency tests](https://github.com/Jdsb06/SELab_project/issues/20)
- Verification: see [[log]] for recorded human runs; do not infer a PASS from a planned test.

## PARA folders — where to put things

| Folder | Meaning | Examples |
| --- | --- | --- |
| `inbox/` | Unprocessed material awaiting research and sorting | Rough source notes, open questions |
| `projects/` | Work with a current project/stage outcome | Stage reviews, AI-session records |
| `areas/` | Recurring team responsibilities | Review conventions, maintenance workflows |
| `resources/` | Reusable technical knowledge | Concurrency, idempotency, rollback research |
| `archive/` | Superseded or completed material worth retaining | Retired notes with provenance |

## Repeatable workflow for the next note

- [ ] Check whether this topic is already covered.
- [ ] Read an actual primary source and record its exact URL/document reference.
- [ ] Write frontmatter: `title`, `type`, `created`, `requirements`, `sources`.
- [ ] Explain the concept **in your own words**, with a ledger example, implications and uncertainty.
- [ ] Link verified issues, ADRs, tests and existing notes.
- [ ] Move the note to the right PARA folder and add its link to this index.
- [ ] Run the relevant skill, do the human review, and record both in [[log]].
- [ ] Validate the vault and skills; save real command outputs/results.
- [ ] Include the required commit help file, push a PR, and obtain independent review.

**Navigation maintenance rule:** When a note is moved, renamed, created, or archived, update its links here, check backlinks, and record the change in [[log]]. Never add a wikilink to a file that does not yet exist.
