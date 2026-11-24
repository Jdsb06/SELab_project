# Stage1 governance

```text
AGENTS.md                           |  57 ++++++++++++++++++++++++
 CONTRIBUTING.md                     |  51 +++++++++++++++++++++
 README.md                           |   9 ++++
 SECURITY.md                         |  21 +++++++++
 docs/ai-policy.md                   |  19 ++++++++
 docs/srs/Financial_Ledger_SRS_2.pdf | Bin 0 -> 124666 bytes
 docs/srs/SRS-1.2-amendment.md       |  52 ++++++++++++++++++++++
 docs/traceability.md                |  86 ++++++++++++++++++++++++++++++++++++
 8 files changed, 295 insertions(+)
```

## 1. What changed

Added the frozen v1.1 SRS snapshot, v1.2 extension amendment, traceability matrix, and the agent, contribution, security, and AI policies. Updated README links to these Stage 1 deliverables. The commit changes documentation and leaves the application's route surface at GET /health.

## 2. Why

SE-1 and SE-5 require a baseline and verification trail. SB-4 requires repository agent instructions. Updating baseline behavior in place would obscure requirements the team has already frozen. The separate amendment assigns EXT-1 through EXT-8 and defines independent disablement and acceptance evidence. The dashboard belongs to a later amendment.

## 3. How it works

Start with the immutable source PDF. Read the extension's acceptance row and link the planned issue in the matrix. The issue, PR, retained test, skill run and human-authored note fill in the rest of the trace. Follow AGENTS.md and the contribution guide for evidence, hook, and human review requirements.

## 4. How it was verified

Run `cmp` against the originally supplied Financial_Ledger_SRS_2.pdf to check the snapshot byte for byte. Run `make check`, `make build`, `actionlint` and `python -m tools.new_help --check-index`. Review EXT-1 through EXT-8 for an acceptance row and disabled-core compatibility.

## 5. Risks, edge cases, and what could break

Issue, PR and vault links remain pending. The extension requirements deliberately defer contract details such as key rotation mechanics and fee rounding to documented design decisions. OAuth, FX, real payments and production deployment are outside the amendment.

## 6. Rollback / how to revert safely

Revert the additive amendment and associated rows together through a reviewed PR. Keep the frozen baseline and historical evidence. If later code implements EXT requirements, assess that code's compatibility before removing the requirements.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| SE-1, SE-5, SB-4, EXT-1 through EXT-8 | [#25](https://github.com/Jdsb06/SELab_project/issues/25), [#29](https://github.com/Jdsb06/SELab_project/issues/29), [#35](https://github.com/Jdsb06/SELab_project/issues/35), [#38](https://github.com/Jdsb06/SELab_project/issues/38), [#39](https://github.com/Jdsb06/SELab_project/issues/39), [#40](https://github.com/Jdsb06/SELab_project/issues/40), [#41](https://github.com/Jdsb06/SELab_project/issues/41), [#42](https://github.com/Jdsb06/SELab_project/issues/42), [#43](https://github.com/Jdsb06/SELab_project/issues/43), [#44](https://github.com/Jdsb06/SELab_project/issues/44), [#45](https://github.com/Jdsb06/SELab_project/issues/45) | [Day 1 PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Adocs%2Fstage1-governance) | baseline byte comparison and requirements review | brain-ingest | PENDING-HUMAN: Distill the frozen baseline, extension boundary and Stage 1 governance rationale. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A can show the distinction between baseline requirements and later extension acceptance. Commit message `docs: record the stage one requirements and workflow`.
