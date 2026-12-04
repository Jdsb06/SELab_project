---
title: PARA Evidence Conventions
type: research
created: 2026-12-04
requirements: [SK-3, SK-4, SK-5, SE-3, SE-5, SB-1, SB-2, SB-3, SB-5, SB-6]
sources:
  - "../../docs/srs/Financial_Ledger_SRS_2.pdf, §§6.1 and 6.3–6.5 (v1.1)"
  - "../index.md"
  - "../log.md"
  - "../../tools/brain_schema.yaml"
  - "../../tools/validate_brain.py"
  - "../../skills/brain-ingest/SKILL.md"
  - "../../skills/brain-refine/SKILL.md"
  - "../../skills/brain-query/SKILL.md"
  - "../../docs/ai-policy.md"
  - "../../docs/traceability.md"
---

# PARA Evidence Conventions

**Research owner: Dayal Gupta.** The team reported in-person source sign-off on 5 December 2026.

## Research question

Where should we keep our research, stage reviews, AI-session notes and skill runs? How can someone follow the links and see what was actually done?

## Where our evidence belongs

For our project, `brain/index.md` is the starting point and `brain/log.md` keeps the run records. The SRS asks for an Obsidian-compatible PARA vault. The folders below are how our team uses it; the metadata rules are our project rules. [SRS §§6.1 and 6.3](../../docs/srs/Financial_Ledger_SRS_2.pdf) · [[index]]

| Location | What we keep here | Example |
| --- | --- | --- |
| `brain/inbox/` | Rough material and questions before making a proper note | A source excerpt that still needs reading and sorting. |
| `brain/projects/` | Notes for a particular stage or piece of work, including stage reviews and AI sessions | [[projects/stage-2-review]] and [[projects/day-2-ai-session]]. |
| `brain/areas/` | Work that stays relevant over time, like review or maintenance procedures | This folder is currently scaffolded; that alone is not a completed evidence note. |
| `brain/resources/` | Sourced research we can use again | [[resources/reconciliation]] and [[resources/sqlite-concurrency]]. |
| `brain/archive/` | Old or replaced material that we still need for its history | Keep the source and a link to its replacement when moving a note here. |
| `brain/index.md` | Links to existing notes and who is working on them | Add a real note link after the file exists. Update the links if it moves. |
| `brain/log.md` | Dated commands, results, review status and things still unclear | Keep the ingest preflight result separate from the author's source review. |
| `docs/testing/` | Detailed test and acceptance results | [Stage 4 results](../../docs/testing/stage-4-results.md). The stage reflection belongs in `brain/projects/`. |

A reviewer needs both the explanation and the evidence. Research belongs in `resources/`, while a review of what worked or failed in one stage belongs in `projects/`. The index connects them, and the log records the actual run.

## Ingest, refine and query evidence

A research note needs a title, type, ISO creation date, requirement IDs and sources in its YAML frontmatter. It should explain the topic, give a project example and say what is still uncertain. The source needs to support the claim we are making. Linking any related note is not enough to finish an ADR citation. [Schema](../../tools/brain_schema.yaml) · [Validator](../../tools/validate_brain.py)

The three Brain skills have different jobs:

- `brain-ingest` checks prerequisites. Then the author reviews the sources, completes the note, updates the index and records the work.
- `brain-refine` helps check the folders, duplicates and links. Any move or merge still needs a review and a log entry.
- `brain-query` finds evidence. The answer should link the note and mention anything it cannot establish.

The scripts only read and check files. They do not write notes or logs. So `PASS preflight` means the prerequisite check passed; it does not mean the research, human review or ten-note Stage 1 requirement is finished. [Ingest](../../skills/brain-ingest/SKILL.md) · [Refine](../../skills/brain-refine/SKILL.md) · [Query](../../skills/brain-query/SKILL.md)

In the log, we should write who actually ran each command. Record automated runs and teammate-led demonstrations with their actual provenance. Reviewing an existing note also does not automatically approve a new draft added later. If an older entry needs correcting, add a dated correction instead of hiding the old result. Our PR needs the AI-assistance disclosure and an independent teammate's review. [AI policy](../../docs/ai-policy.md) · [[log]]

## Example: requirement, issue, note, ADR, code and test

For the reconciliation topic, start from **FR-5 in SRS §4.5** and [issue #5](https://github.com/Jdsb06/SELab_project/issues/5). Then I would open [[resources/reconciliation]], follow [ADR 0002](../../docs/adr/0002-sqlite-wal.md), and look at [the scan code](../../app/application/reconciliation.py). The balanced and mismatched cases are in [the integration tests](../../tests/integration/test_reconciliation.py). [PR #64](https://github.com/Jdsb06/SELab_project/pull/64) links the implementation work. The [traceability matrix](../../docs/traceability.md) connects this with the [simulate-transfer skill](../../skills/simulate-transfer/SKILL.md).

For an actual run, add the tested SHA, command, environment and observed result also. The tested code SHA, approved PR head and merge SHA can be different, so each should be named clearly. For example, [Kanav's #102](https://github.com/Jdsb06/SELab_project/pull/102) reports testing `105cec465606f8142507d1efbf78a809b756c742`, while Dayal's approval is on report head `ed3ffa73fe25d15e017afea2c09bf7f3784f78a9`. Approval of that report does not establish that the human-led session happened. [[resources/protected-branches-release-evidence]]

## Stage 1 and citation limits

The team needs ten distinct sourced research notes, an ingest trail and a Stage 1 review. The Stage 1 trail is complete when the team links the sourced notes, actual ingest runs and reviewed stage reflection.

We track ingestion in [#14](https://github.com/Jdsb06/SELab_project/issues/14), ADR and skill citations in [#34](https://github.com/Jdsb06/SELab_project/issues/34), stage reviews in [#33](https://github.com/Jdsb06/SELab_project/issues/33), and traceability in [#29](https://github.com/Jdsb06/SELab_project/issues/29). If another person's source or review is still needed, it should stay listed as pending with an owner in the dated report.
