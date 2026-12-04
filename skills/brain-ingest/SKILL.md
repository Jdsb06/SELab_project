---
name: brain-ingest
description: Prepare human-authored sourced research ingestion into the project Second Brain.
metadata:
  version: "1.0"
---

# brain-ingest

Trigger: Prepare human-authored sourced research ingestion into the project Second Brain.

1. Inspect the primary source and search existing notes before adding evidence.
2. Run scripts/run.py --source TITLE-OR-URL; it validates prerequisites without writing notes.
3. The human writes metadata, summary, sources and requirement links in the appropriate PARA folder.
4. The human updates navigation and brain/log.md, validates strictly and requests peer review.

Expected output: Validated preflight and a human-reviewed workflow outcome with citations and a run log.

Pass/fail: Fail on missing prerequisites, unresolved evidence or incomplete human review. A preflight PASS alone does not complete this skill.

Brain citation: [[log#brain-ingest — connect the SQLite source to FR-3]]

Evidence conventions: [[resources/para-evidence-conventions#Ingest, refine and query evidence]] explains note metadata, source review and why preflight is separate from human completion. The new note is a Dayal review draft.

Use [the launcher](scripts/run.py) from the repository environment. Evaluate with
[the expected cases](evals/cases.yaml). Scripts never author brain notes or run logs.

Stage 1 requires at least ten distinct sourced notes across the team. Use
`tools/brain_schema.yaml` for required note metadata and retain human authorship.
