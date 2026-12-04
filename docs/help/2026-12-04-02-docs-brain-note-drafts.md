# Brain note drafts

```text
brain/index.md                               |  8 ++++
 brain/log.md                                 | 18 +++++++++
 brain/resources/integer-minor-units-draft.md | 53 +++++++++++++++++++++++++
 brain/resources/local-setup-health-draft.md  | 55 ++++++++++++++++++++++++++
 brain/resources/wallet-seed-funding-draft.md | 58 ++++++++++++++++++++++++++++
 5 files changed, 192 insertions(+)
```

## 1. What changed

Added three clearly labeled Brain review drafts for local setup and health,
integer paise/cents, and wallet creation/demo seed funding. Linked them from the
index and recorded the source list and ingest-preflight outputs in the Brain
log. Added no runtime code or test files.

## 2. Why

This prepares the three research topics requested for review and points to
NFR-6, FR-1, TQ-3 and TQ-6. The drafts explain the existing implementation and
tests without claiming human research, new verification, or release approval.

## 3. How it works

Each note records a research question, the project decision in plain language,
an example, source paths, related requirements/tests, and review prompts. The
index marks them as AI-assisted drafts and leaves the team research checklist
open. The log records three `brain-ingest` preflight commands and their exact
observed output; it explicitly says human review remains outstanding.

## 4. How it was verified

All three ingest preflights printed `PASS preflight; human source review, vault
edits, links and log still required`. The following also passed locally:

```sh
.venv/bin/python -m tools.validate_brain --strict
.venv/bin/python -m tools.validate_skills --strict
.venv/bin/python -m pytest -q -p no:cacheprovider tests/integration/test_health.py tests/unit/test_ledger_rules.py tests/integration/test_day7_money.py tests/integration/test_seed.py tests/e2e/test_wallet_workflows.py
```

Pytest reported 28 passed and one Starlette `TestClient` deprecation warning.
`git diff --check` passed. These results validate the drafts and related
existing behaviors; they do not establish that Ayush has personally performed
the live walkthrough.

## 5. Risks, edge cases, and what could break

The health endpoint is a liveness response and does not test database
readiness. Money values must remain exact integer minor units with currency
attached. Seed funding is limited to an initialized demo database under the
system temporary directory with both explicit demo settings. A preflight does
not satisfy human source review or peer review. The notes are not counted as
human-authored research until Ayush edits and attests to them.

## 6. Rollback / how to revert safely

This change is documentation-only. Revert its commit to remove the three draft
notes, index/log entries, and help file; no database or runtime state changes.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| NFR-6, TQ-3 | [#11](https://github.com/Jdsb06/SELab_project/issues/11), [#19](https://github.com/Jdsb06/SELab_project/issues/19) | [Draft branch review](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Acodex%2Fbrain-note-drafts) | `tests/integration/test_health.py` | `local-check` | [[resources/local-setup-health-draft]] |
| FR-1, TQ-6 | [#1](https://github.com/Jdsb06/SELab_project/issues/1), [#22](https://github.com/Jdsb06/SELab_project/issues/22) | [Draft branch review](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Acodex%2Fbrain-note-drafts) | `tests/unit/test_ledger_rules.py`, `tests/integration/test_day7_money.py` | `brain-ingest` | [[resources/integer-minor-units-draft]] |
| FR-1, TQ-3 | [#1](https://github.com/Jdsb06/SELab_project/issues/1), [#19](https://github.com/Jdsb06/SELab_project/issues/19) | [Draft branch review](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Acodex%2Fbrain-note-drafts) | `tests/integration/test_seed.py`, `tests/e2e/test_wallet_workflows.py` | `brain-ingest` | [[resources/wallet-seed-funding-draft]] |

## 8. Suggested owner and Conventional Commit message

Suggested owner A (Ayush), with a teammate to review after his edits. Commit
`docs(brain): draft setup money and seed notes`.
