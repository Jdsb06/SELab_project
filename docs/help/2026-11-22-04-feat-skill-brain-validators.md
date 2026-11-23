# Skill brain validators

```text
docs/testing/stage-1-skill-evaluation.md |   9 +++
 pyproject.toml                           |   2 +
 skills/brain-ingest/SKILL.md             |  28 +++++++
 tests/unit/test_validators.py            | 127 +++++++++++++++++++++++++++++++
 tools/brain_schema.yaml                  |   5 ++
 tools/frontmatter.py                     |  63 +++++++++++++++
 tools/validate_brain.py                  |  83 ++++++++++++++++++++
 tools/validate_skills.py                 |  67 ++++++++++++++++
 8 files changed, 384 insertions(+)
```

## 1. What changed

Added read-only brain and skill validators, a YAML note schema, and fixture tests for structure, references and strict mode. Shipped the SK-3 human workflow and a Stage 1 evaluation record. The existing vault still contains only its directory placeholders.

## 2. Why

SK-3, TQ-7 and SB-1/SB-3 require an inspectable knowledge workflow and usable citations. Enforcing the final vault prerequisites before a human can add research would make Day 1 CI fail by design. Default mode flags missing bootstrap files and unresolved human tasks while rejecting malformed evidence. Strict mode requires the team to address those warnings before submission.

## 3. How it works

The brain checker reads PARA directory names and required keys from the schema, then parses Markdown frontmatter and resolves wikilinks by path or unique filename. It also checks referenced headings or block markers. The skill checker validates named metadata, ordered steps, and brain citations. It delegates link resolution to the same helper. Files are read without mutation.

## 4. How it was verified

Run `make check`, `make build`, `python -m tools.validate_skills` and `python -m tools.validate_brain` using the virtual environment. Fixture tests cover bad YAML and shape, missing entries, required references, broken anchor or note targets, invalid IDs, and strict promotion. The initial repository passes with warnings. Both strict commands should fail until humans add the missing evidence.

## 5. Risks, edge cases, and what could break

Short wikilinks become ambiguous when multiple folders contain the same name. Use a vault-relative path to disambiguate. Future note types and metadata changes need a coordinated schema change. A passing bootstrap check by itself gives no evidence that SK-3 was run on real notes.

## 6. Rollback / how to revert safely

Revert the tools and schema together if needed. Preserve any notes already authored. Add compatibility handling before changing an adopted note schema.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| SK-3, TQ-7, SB-1, SB-3 | [#14](https://github.com/Jdsb06/SELab_project/issues/14), [#23](https://github.com/Jdsb06/SELab_project/issues/23), [#32](https://github.com/Jdsb06/SELab_project/issues/32), [#34](https://github.com/Jdsb06/SELab_project/issues/34) | [Day 1 PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fskill-brain-validators) | tests/unit/test_validators.py | brain-ingest | PENDING-HUMAN: Document PARA navigation, schema fields and citation conventions. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A can demonstrate a resolvable citation and a strict-mode failure. Commit message `feat(tools): validate skills and the human vault`.
