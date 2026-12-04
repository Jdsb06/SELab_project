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

**Prepared for Dayal Gupta (BT2024167). AI-assisted draft for his review; independent peer review pending.**

## Research question

Where should our team put research, stage reviews, AI-session accounts and skill outcomes so a reviewer can follow a requirement to real evidence?

## Where our evidence belongs

The SRS specifies an Obsidian-compatible PARA vault, with `brain/index.md` as its entry point and `brain/log.md` for skill runs. These are our project conventions, not a claim that PARA itself mandates this schema. [SRS §§6.1 and 6.3](../../docs/srs/Financial_Ledger_SRS_2.pdf) · [[index]]

| Location | Team use | Concrete example |
| --- | --- | --- |
| `brain/inbox/` | Unprocessed sources and questions awaiting a researched conclusion | A rough source excerpt before ingestion. |
| `brain/projects/` | Evidence tied to a stage or deliverable, including stage reviews and significant AI-session accounts | [[projects/stage-2-review]] and [[projects/day-2-ai-session]]. |
| `brain/areas/` | Ongoing responsibilities and reusable team procedures | A future maintenance/review procedure; the current folder is scaffolded rather than evidence of a completed note. |
| `brain/resources/` | Distilled, sourced research reusable across operations | [[resources/reconciliation]] and [[resources/sqlite-concurrency]]. |
| `brain/archive/` | Superseded evidence with provenance retained | Retired material must retain enough history to explain what replaced it. |
| `brain/index.md` | Navigation and topic ownership | Add resolvable links when notes exist, and repair backlinks when moving them. |
| `brain/log.md` | Dated skill commands, actual results, author/review status and uncertainty | Record an ingest preflight separately from the author's source review. |
| `docs/testing/` | Detailed engineering test and acceptance reports | [Stage 4 results](../../docs/testing/stage-4-results.md); a test report does not replace a stage reflection. |

## Ingest, refine and query evidence

Every research note needs `title`, `type`, ISO `created`, requirement IDs and nonempty `sources` in YAML frontmatter. It should answer a question in the author's own words, cite the source location, and state its limits. Sources should support the specific claim; a generic note link cannot close an unrelated ADR gap. [Schema](../../tools/brain_schema.yaml) · [Validator](../../tools/validate_brain.py)

`brain-ingest` validates prerequisites before the human reviews sources and writes, indexes and logs the note. `brain-refine` checks organization, duplicates and links before the human records any moves or merges. `brain-query` locates relevant notes, after which the answer must cite the evidence and identify uncertainty. Their launchers are read-only and never author notes or logs. A `PASS preflight` is not proof of research completion, independent approval, or ten accepted Stage 1 notes. [Ingest](../../skills/brain-ingest/SKILL.md) · [Refine](../../skills/brain-refine/SKILL.md) · [Query](../../skills/brain-query/SKILL.md)

The log should distinguish a command Codex executed from a command Dayal executed. Likewise, Dayal reporting that he reviewed existing resources does not approve later drafts automatically. Preserve earlier entries and append dated corrections when needed. AI assistance is disclosed in the PR; an independent teammate reviews the changes before team acceptance. [AI policy](../../docs/ai-policy.md) · [[log]]

## Example: requirement, issue, note, ADR, code and test

For reconciliation, start with **FR-5 in SRS §4.5** and [issue #5](https://github.com/Jdsb06/SELab_project/issues/5). Follow [[resources/reconciliation]] to [ADR 0002](../../docs/adr/0002-sqlite-wal.md), then [the scan implementation](../../app/application/reconciliation.py), and the balanced/mismatched cases in [the integration suite](../../tests/integration/test_reconciliation.py). [PR #64](https://github.com/Jdsb06/SELab_project/pull/64) is implementation evidence. The [traceability matrix](../../docs/traceability.md) connects those artifacts and the [simulate-transfer skill](../../skills/simulate-transfer/SKILL.md).

A verification record adds the exact tested SHA, command, environment and observed outcome. The PR head, the implementation revision tested in a report and the merge SHA may differ; retain each with its meaning. For example, [Kanav's #102](https://github.com/Jdsb06/SELab_project/pull/102) documents a rehearsal of `105cec465606f8142507d1efbf78a809b756c742`, while Dayal's approval covers the report head `ed3ffa73fe25d15e017afea2c09bf7f3784f78a9`. An approved rehearsal report does not prove a human-led Stage 4 session happened. [[resources/protected-branches-release-evidence]]

## Stage 1 and citation limits

Stage 1 requires ten distinct sourced research notes across the team, an ingest trail and a stage review. Two drafts help that effort but do not establish the full requirement. Track source/ingest evidence in [#14](https://github.com/Jdsb06/SELab_project/issues/14), note/ADR/skill citations in [#34](https://github.com/Jdsb06/SELab_project/issues/34), stage reflections in [#33](https://github.com/Jdsb06/SELab_project/issues/33), and cross-artifact links in [#29](https://github.com/Jdsb06/SELab_project/issues/29). Missing peer sources remain explicit owner tasks in the dated report; never invent a note or reviewer to make the table look complete.
