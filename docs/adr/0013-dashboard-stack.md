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

## Brain evidence

[[resources/dashboard-serving-and-state]] ([dashboard serving and state](../../brain/resources/dashboard-serving-and-state.md))
covers the React bundle, same-origin serving, feature switch, in-memory
credentials and browser verification. [[resources/integer-minor-units]]
explains safe amount handling. [[resources/reconciliation]] explains why an
error cannot appear as a successful reconciliation.
[Manual acceptance](../testing/dashboard-manual-acceptance.md) tracks the
team's dashboard walkthrough.
