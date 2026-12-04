---
name: brain-query
description: Search the Second Brain to answer engineering questions with traceable note citations.
metadata:
  version: "1.0"
---

# brain-query

Trigger: Search the Second Brain to answer engineering questions with traceable note citations.

1. Run scripts/run.py --query TERM; no matching evidence or invalid vault fails.
2. Follow returned note links and check primary sources before forming an answer or ADR draft.
3. Cite vault-relative wikilinks and headings; identify contradictory or missing evidence.
4. The human records question, cited notes, uncertainty and outcome in brain/log.md.

Expected output: Validated preflight and a human-reviewed workflow outcome with citations and a run log.

Pass/fail: Fail on missing prerequisites, unresolved evidence or incomplete human review. A preflight PASS alone does not complete this skill.

Brain citation: [[log#brain-query — why use `BEGIN IMMEDIATE` for a transfer?]]

Evidence conventions: [[resources/para-evidence-conventions#Example: requirement, issue, note, ADR, code and test]] provides a requirement-to-test trail and distinguishes tested, reviewed and merged revisions. The new note is a Dayal review draft.

Use [the launcher](scripts/run.py) from the repository environment. Evaluate with
[the expected cases](evals/cases.yaml). Scripts never author brain notes or run logs.
