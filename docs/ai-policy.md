# AI-assisted development policy

Use AI to explore alternatives, draft source changes, propose tests and explain
failures. The assigned team member checks the proposed contribution against
the frozen requirements and takes responsibility for every line merged.

Every AI-assisted PR needs a human review and an accurate disclosure describing
the AI's role. The author demonstrates failing tests and recovery when
applicable. Reviewers must be able to explain changes during the Stage 4 live
walkthrough. Deterministic CI and independent human approval are the merge
gates.

Keep secrets, production records, credentials and private fixture data out of
AI prompts. Share minimal sanitized examples. A person records significant AI
sessions in the vault with goals, approaches, outcomes and limitations, then
submits the evidence through a PR. AI can identify source material and evidence
to capture. The human writes, edits and indexes every vault note.

PENDING-HUMAN: Add the Day 1 AI-session record with the scope, results, and decisions the team reviewed.
