---
title: Dashboard serving, credentials and correctness
type: research
created: 2026-12-05
requirements: [EXT-9, FR-2, FR-5, NFR-3, SE-7]
sources:
  - "docs/srs/SRS-1.2-amendment.md"
  - "docs/user-guide-dashboard.md"
  - "app/main.py"
  - "frontend/src/App.tsx"
  - "frontend/src/money.ts"
  - "tests/integration/test_dashboard.py"
  - "frontend/e2e/dashboard.spec.ts"
---

# Dashboard serving, credentials and correctness

Vite builds a React and TypeScript bundle. The API serves the static files
at `/app` on the same origin as the ledger routes. Browser hash navigation
keeps the navigation state client-side. An installation can leave the
dashboard disabled while the core API remains available. Tests check the
feature switch and the content security policy.
[Application](../../app/main.py) · [Dashboard integration test](../../tests/integration/test_dashboard.py)

## What the dashboard has to show

Admin and merchant keys stay in React state. Clearing them or reloading the
page removes them from the active session. The UI parses amounts with integer
utilities and checks bounds before sending JSON. The transfer view lets a
reviewer distinguish exact replay, a changed-payload conflict and actual
outcomes from concurrent requests. Reconciliation shows its returned result
and displays request failures as errors. Keyboard navigation, focus, labelled
controls and status feedback are part of the review.
[App](../../frontend/src/App.tsx) · [Amount handling](../../frontend/src/money.ts) ·
[Browser acceptance tests](../../frontend/e2e/dashboard.spec.ts) ·
[[resources/integer-minor-units]] · [[resources/reconciliation]]

The browser suite and feature-switch checks prove the tested cases on
disposable data. Record personal keyboard and visual observations in the
manual walkthrough report. [Guide](../../docs/user-guide-dashboard.md) ·
[Manual acceptance](../../docs/testing/dashboard-manual-acceptance.md)
