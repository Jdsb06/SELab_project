---
name: brain-refine
description: Inspect and guide human cleanup of PARA notes, duplicates and broken references.
metadata:
  version: "1.0"
---

# brain-refine

Trigger: Inspect and guide human cleanup of PARA notes, duplicates and broken references.

1. Run scripts/run.py; missing navigation or broken notes fails preflight.
2. The human reviews duplicate candidates, moves notes into PARA and merges only with provenance retained.
3. The human repairs inbound links and index navigation, runs strict validation and logs changes.
4. Review the vault diff in a peer-reviewed PR.

Expected output: Validated preflight and a human-reviewed workflow outcome with citations and a run log.

Pass/fail: Fail on missing prerequisites, unresolved evidence or incomplete human review. A preflight PASS alone does not complete this skill.

Brain citation: [[log#brain-refine — check where the evidence lives]]

Evidence conventions: [[resources/para-evidence-conventions#Where our evidence belongs]] explains the team's PARA destinations, navigation and provenance. The new note is a Dayal review draft.

Use [the launcher](scripts/run.py) from the repository environment. Evaluate with
[the expected cases](evals/cases.yaml). Scripts never author brain notes or run logs.
