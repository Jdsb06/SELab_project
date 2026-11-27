# Merchant prerequisite contract

## 1. What changed

Added the EXT-1 through EXT-4 follow-up contract and ADR 0011. Updated architecture, API design, amendment references and traceability. No runtime routes or database records change in this documentation commit.

## 2. Why

EXT-2 requires reserved authorization while the older draft explicitly omitted holds. EXT-1 requires local credential provisioning and metadata-only responses. The contract resolves these stale drafts before implementation under SE-2, SE-3 and SE-5. In-memory holds and HTTP raw-key issuance were rejected for durability and secrecy.

## 3. How it works

Read the prerequisite contract from activation through storage. Follow the endpoint table into authorization, full capture and cumulative refunds. The generic reserved-funds port protects both core and extension debits. Fixed hold expiry, integer rounding, retained fees and feature-off behavior are specified so implementation and tests have deterministic acceptance criteria.

## 4. How it was verified

Baseline make check: 186 passed, 95.60% coverage; both strict validators passed. For this documentation commit run .venv/bin/python -m tools.check_docs, .venv/bin/python -m tools.new_help --check-index and git diff --cached --check; expect exit 0. Runtime test-first work starts on the dependent credential branch.

## 5. Risks, edge cases, and what could break

The contract adds financial workflow decisions that need independent human review. Existing Stage 2 diagrams retain historical context and point to this follow-up. EXT-5 through EXT-9 remain pending, and this design does not claim a finished merchant backend or dashboard.

## 6. Rollback / how to revert safely

Revert this documentation commit and regenerate the help index if later entries conflict. No schema migration or financial rollback is necessary; stop dependent implementation branches before removing their governing design.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| [EXT-1 through EXT-4](../srs/SRS-1.2-amendment.md) and the requirements above | [#38](https://github.com/Jdsb06/SELab_project/issues/38), [#39](https://github.com/Jdsb06/SELab_project/issues/39), [#40](https://github.com/Jdsb06/SELab_project/issues/40), [#41](https://github.com/Jdsb06/SELab_project/issues/41) | [#70](https://github.com/Jdsb06/SELab_project/pull/70) | [Prerequisite contract](../design/merchant-prerequisites.md) | [local-check](../../skills/local-check/SKILL.md) | PENDING-HUMAN: Distill prerequisite contract decisions and record the significant AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A. Conventional Commit: `docs(merchant): define credential and authorization prerequisites`. Ownership is proposed; the actual commit author remains the configured operator. A teammate must independently review this AI-assisted change and explain its behavior during the live walkthrough.
