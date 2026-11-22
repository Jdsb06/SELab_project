# Team Bhole Chature engineering instructions

Read SRS v1.1 in `docs/srs/Financial_Ledger_SRS_2.pdf`, the project brief, and
the AI-Assisted SDLC workflow before making project changes. The release
baseline is frozen. Review applicable amendments in `docs/srs/`.

## Repository map

- `app/api/` contains HTTP boundaries. `app/domain/` contains ledger rules.
  `app/providers/` contains persistence and external effect interfaces.
  `app/extensions/` holds additive merchant capabilities.
- `tests/` contains unit, integration, end-to-end, and security suites.
  `tools/` holds read-only validators, evidence and release tools.
- `docs/` holds requirements, design, ADRs, API docs, tests and commit help.
  `skills/` holds versioned workflows. `brain/` is the human-owned vault.
- `.github/` holds workflows, review templates and ownership rules.

Use `make setup`, `make lint`, `make type`, `make test`, `make cov`,
`make build`, `make check` and `make run`. Use `actionlint` for workflows.
Run the skill and brain validators in the virtual environment. Use strict
validation for stage submission.

## Standing rules

1. **R1** The vault is human-owned. AI may create empty PARA folders with
   `.gitkeep` and write validators under `tools/`. AI may read authorized notes
   for citations. Use `PENDING-HUMAN: <describe the note needed>` when a
   citation is unavailable and list each unresolved need in the day report.
2. **R2** Each commit adds exactly one numbered help file using
   `tools/new_help.py` and refreshes the index. Complete all eight sections.
3. **R3** Use a short-lived task branch and incremental Conventional Commits.
   Keep every commit green. Report commands, suggested owners and PR bodies.
   Never commit directly to `main`. Target six to ten commits per day and
   distribute proposed ownership across A, B, C and D.
4. **R4** Write a failing test before changing behavior. Retain regression tests
   and the coverage gate. Treat unexpected failures as defects to investigate.
5. **R5** Use checked signed 64-bit integer minor units, UTC timestamps, opaque
   prefixed IDs and one currency per operation. Floats, Decimal and FX are
   prohibited in money paths.
6. **R6** Keep secrets out of code, logs, responses and prompts. Use environment
   configuration with a tracked example, validate inputs, and hash API keys at rest.
7. **R7** Preserve FR-1 through FR-5. Number additive requirements as EXT entries,
   amend the SRS before implementation, and provide a way to disable extensions.
8. **R8** Keep persistence and external effects behind `app/providers/` interfaces.
   Domain code cannot import SQLite.
9. **R9** Stop on conflicting or ambiguous requirements and ask the team to decide.
10. **R10** End the day with built scope, commits and owners, verification commands,
    CI expectations, requirement coverage, human tasks, risks and next-day assumptions.
11. **R11** The later frontend calls documented endpoints and formats amounts for
    display. Use strings or BigInt for amounts. Reject input above
    `Number.MAX_SAFE_INTEGER` with a clear message. Keep keys only in memory or
    session storage and out of bundles. Funding guidance is limited to a
    read-only hint for the disposable seed CLI.

Humans review and own every AI-assisted change. Disclose AI use in the PR and
ask a team member to create the AI-session evidence when required. Follow
[the AI policy](docs/ai-policy.md).
