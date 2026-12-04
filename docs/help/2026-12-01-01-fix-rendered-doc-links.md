# Rendered doc links

```text
tests/unit/test_docs.py | 23 +++++++++++++++++++++++
 tools/check_docs.py     | 23 ++++++++++++++++++++++-
 2 files changed, 45 insertions(+), 1 deletion(-)
```

## 1. What changed

`tools/check_docs.py` now retargets parsed Markdown links between rendered pages to their HTML files. `tests/unit/test_docs.py` covers navigation from README to a guide and back, reference syntax, a fragment and untouched external and source-code links.

## 2. Why

SE-7 documentation is rendered as HTML by CI. The validator previously found Markdown sources while the generated HTML still linked to `.md` files absent from the artifact. Rewriting rendered HTML with a text substitution could corrupt code examples and external URLs, so the tool adjusts parsed link tokens before rendering.

## 3. How it works

The renderer computes the set of inputs that receive HTML outputs. For each parsed relative Markdown link, it resolves the destination against the source page. A known destination gets an `.html` suffix while preserving its relative path, query and fragment. Validation still checks the original Markdown paths.

## 4. How it was verified

`pytest -q tests/unit/test_docs.py` first failed because the README HTML linked to `docs/guide.md`. After the fix, both tests and the full `make check` passed. `python -m tools.check_docs` rendered the tree with all checked links resolving.

## 5. Risks, edge cases, and what could break

This only links pages included in the HTML artifact. Source code references and third-party URLs keep their original spelling. A destination fragment still depends on an anchor being present in the generated HTML.

## 6. Rollback / how to revert safely

Revert this commit to restore the previous Markdown rendering and remove the navigation regression. The generated outputs can be rebuilt by rerunning the checker.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| SE-7, TQ-8 | [#31](https://github.com/Jdsb06/SELab_project/issues/31) | PENDING-HUMAN: Link the operator guide review. | [HTML links regression](../../tests/unit/test_docs.py) | [local-check](../../skills/local-check/SKILL.md) | PENDING-HUMAN: Record how the published documentation bundle is verified. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A with D reviewing the documentation output. Commit `fix(docs): link rendered pages to HTML targets`.
