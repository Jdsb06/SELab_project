# 0013. React dashboard served by the API

- Status: Technical decision; independent human review pending
- Date: 2026-11-27
- Requirements: EXT-9, FR-1 through FR-5, NFR-3, SE-7

## Decision and alternatives

Use pinned Vite, React and strict TypeScript with generated OpenAPI types.
Build assets under frontend/dist and serve them at /app in the Python runtime.
Use hash routing so static assets require no API catch-all routing. A separate
frontend service was rejected because the assigned deployment is one API image.
A server template UI would not provide the requested React testing toolchain.

## Security and correctness

Credentials stay in component memory. BigInt/string utilities handle minor
units and reject unsafe JSON numeric input. Financial effects remain behind
the existing API and provider boundary. CSP permits same-origin external
scripts and styles only. Feature-off responses are 404 without touching core
routes. Missing backend capabilities are visible errors, not invented results.

## Verification

Use Vitest, Testing Library, Playwright and axe against disposable storage.
Retain the backend coverage threshold and add frontend coverage >=85%.
Verify the final container needs no Node executable.

[[resources/integer-minor-units]] ([browser amount handling](../../brain/resources/integer-minor-units.md#decision-and-reasoning)) covers BigInt input parsing and the precision limit of JavaScript numbers.

PENDING-HUMAN: Distill the dashboard stack, same-origin serving, memory-only keys,
and accessible correctness demonstrations. Record AI-session review.

[[resources/reconciliation]] ([drift and failed-scan handling](../../brain/resources/reconciliation.md#how-drift-is-reported)) supports the rule that reconciliation errors cannot display PASS. [Dayal's session draft](../../brain/projects/dayal-evidence-ai-session.md#merchant-and-dashboard-decisions-checked-against-sources) links the stack, credential-state and amount-safety source files; [two browser rehearsal records](../testing/dashboard-manual-acceptance.md) provide observed outcomes. These drafts do not replace the pending independent design/AI-session review.
