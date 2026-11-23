---
name: brain-ingest
description: Guide a human through adding sourced research and evidence to the Second Brain.
trigger: A team member needs to record a source, decision input, experiment, or review finding.
steps:
  - Read the primary source and identify the relevant requirement or engineering question.
  - The human author checks for existing notes and chooses the appropriate PARA folder.
  - The human author writes a dated summary with sources and links to related evidence.
  - The human author updates vault navigation and records the run in the activity log.
  - Run the strict validators and ask a teammate to review the note through a pull request.
expected_output: Human-authored notes with source citations, context, requirement IDs, and resolvable links.
pass_fail: Pass when strict validation and source review succeed. Fail on missing prerequisites or evidence.
brain_refs:
  - 'PENDING-HUMAN: Write a distilled note on evidence quality and the brain-ingest workflow.'
---

# Ingest research

The human author owns every vault edit. Use `tools/brain_schema.yaml` for note
metadata and cite the primary source by title and section or URL. Capture what
the source shows, how it affects the project, and any uncertainty. Connect
related notes with Obsidian wikilinks and include known issue and PR links.

For the Stage 1 exercise, collect at least ten distinct sourced notes across the
team. Run `python -m tools.validate_brain --strict` and
`python -m tools.validate_skills --strict` in the project environment. The
human author records the run in the vault log. Record the evaluation outcome
in the stage's testing documentation.
