# Dashboard accessibility

```text
frontend/e2e/dashboard.spec.ts |  42 +++++++
 frontend/src/style.css         | 249 +++++++++++++++++++++++++++++++++--------
 frontend/src/ui.tsx            |   2 +-
 3 files changed, 246 insertions(+), 47 deletions(-)
```

## 1. What changed

Replace the whole-app invert filter with explicit light and dark color tokens. Keep the mobile navigation horizontally scrollable without widening the page, show the theme control at narrow widths, and make scrollable API responses keyboard-focusable. Add browser regressions for theme rendering and mobile navigation.

## 2. Why

The old dark theme inverted the rendered dashboard, changing controls and focus cues along with the background. The mobile breakpoint also hid the only theme control. Axe found that scrollable API response blocks could not receive keyboard focus. These fixes address EXT-9's theme and keyboard-accessibility requirements without adding financial behavior or changing the frozen ledger release.

## 3. How it works

`frontend/src/style.css` defines surface, text, border, action, notice and error colors on `.layout`; `.layout.dark` overrides the tokens and sets `color-scheme: dark`. The mobile breakpoint gives navigation its own horizontal scroll area and retains the theme button in a compact footer row. `Result` in `frontend/src/ui.tsx` sets `tabIndex={0}` on JSON output so keyboard users can scroll long responses. E2E checks assert the rendered theme, narrow viewport width, theme control visibility, and page navigation.

## 4. How it was verified

The theme and mobile regressions failed against the original stylesheet and passed after the fix. `make check` passed 387 backend tests at 95.74% total coverage. Frontend lint, typecheck, 17 unit tests, production build, generated API type check and the 350 KB bundle budget passed. `npm run e2e -- --project=chromium --project=webkit` passed all 12 tests, including accessibility and real-backend flows. `make build`, skill and brain validators, six Mermaid renders, and `bash scripts/release.sh --dry-run v1.0.0` passed. Local Firefox could not launch its downloaded Nightly binary because it failed to create a profile; run the Firefox CI project on a supported runner.

## 5. Risks, edge cases, and what could break

The fixed color palette should be rechecked if dashboard surfaces or status colors are added. Mobile navigation intentionally scrolls inside the nav. Firefox is not locally verified on this Mac; its project remains configured for CI.

## 6. Rollback / how to revert safely

Revert this commit to restore the prior styles and response markup. No API, configuration, or stored ledger data changes are involved.

## 7. Traceability row

EXT-9 → PENDING-HUMAN: link the dashboard tracking issue and independent review → this proposed PR → `frontend/e2e/dashboard.spec.ts` and its axe checks → `local-check` → PENDING-HUMAN: record the independent walkthrough. Requirement source: [SRS v1.2 amendment](../srs/SRS-1.2-amendment.md#ext-9-merchant-dashboard).

## 8. Suggested owner and Conventional Commit message

Suggested owner A. `fix(frontend): improve dashboard theme and keyboard access`.
