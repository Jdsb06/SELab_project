# Core release version

```text
app/main.py    | 2 +-
 openapi.yaml   | 2 +-
 pyproject.toml | 2 +-
 3 files changed, 3 insertions(+), 3 deletions(-)
```

## 1. What changed

Set the package metadata, FastAPI metadata, and frozen OpenAPI snapshot to 1.0.0.

## 2. Why

The Day 5 handoff and Stage 4 walkthrough target v1.0.0. The release script rejected that tag while the distribution was version 0.1.0.

## 3. How it works

The release dry run compares the requested tag against pyproject.toml. The application and checked-in contract now report the same version as the distribution.

## 4. How it was verified

The release dry run rejected v1.0.0 before the change and rendered the changelog after it. The contract suite checks the generated schema against openapi.yaml.

## 5. Risks, edge cases, and what could break

Publish only after the exact reviewed commit passes the release checks and the team completes the walkthrough.

## 6. Rollback / how to revert safely

Revert the version commit before publishing to restore development metadata.

## 7. Traceability row

Stage 4 → [#59](https://github.com/Jdsb06/SELab_project/issues/59) → proposed release PR → [contract tests](../../tests/integration/test_contract.py) → [local-check](../../skills/local-check/SKILL.md) → PENDING-HUMAN: Stage 4 review and release evidence.

## 8. Suggested owner and Conventional Commit message

Suggested owner D. cd(release): prepare core version 1.0.0.
