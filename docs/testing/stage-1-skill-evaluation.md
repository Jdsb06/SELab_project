# Stage 1 skill evaluation

| Skill | Case | Evidence | Outcome |
| --- | --- | --- | --- |
| SK-3 brain-ingest | Validate the checked-in skill contract against the provisional note schema | `python -m tools.validate_skills` | Structural check passes with a pending human citation |
| SK-3 brain-ingest | Validate clean and malformed fixture vaults, metadata, citations and links | `python -m pytest tests/unit/test_validators.py` | Automated cases exercise accepted and rejected input |
| SK-3 brain-ingest | Run the workflow with primary sources, at least ten human-written notes and a log entry | Human review, vault log, strict validation | Pending team run before Stage 1 submission |

PENDING-HUMAN: Record the first Stage 1 brain-ingest evaluation and link its source notes, vault log entry, PR and stage review.
