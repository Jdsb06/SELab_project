# Merchant prerequisite PR bodies and Git commands

Each branch contains one logical Conventional Commit and one new numbered help file.
The stack is pending independent human review. Merge parents first and retarget children to main.
Do not use squash merges that erase individual help/commit evidence.

## Commands used

Commit commands, executed on their matching branches after staging and green checks:

```sh
git commit -m 'docs(merchant): define credential and authorization prerequisites'
git commit -m 'feat(merchant): provision and authenticate scoped credentials'
git commit -m 'feat(payments): reserve authorizations and capture atomically'
git commit -m 'feat(payments): post checked platform fees with capture'
git commit -m 'feat(payments): append bounded idempotent refunds'
git commit -m 'test(merchant): verify real HTTP and restart acceptance'
git commit -m 'docs(merchant): publish guide and prerequisite handoff'
```

```sh
git fetch origin --prune
git switch -c docs/merchant-prerequisites origin/main
git switch -c feat/merchant-credentials
git switch -c feat/payment-authorization
git switch -c feat/capture-fees
git switch -c feat/payment-refunds
git switch -c test/merchant-acceptance
git switch -c docs/merchant-handoff
```

Each switch followed completion and green checks for its parent. Implementation and test changes
were staged explicitly, then `python -m tools.new_help --date 2026-11-27 KIND SLUG` generated
the matching help file. Every help file was completed and the index staged before commit.
The [R10 report](day-6-prerequisites-r10.md) lists exact subjects, hashes and verification.

Pushes and PR creation used the following forms. Body files below held the exact text reproduced
under each PR. The temporary body files are not project deliverables; the bodies are also saved on GitHub.

```sh
git push origin docs/merchant-prerequisites feat/merchant-credentials feat/payment-authorization feat/capture-fees feat/payment-refunds
git push origin test/merchant-acceptance
git push origin docs/merchant-handoff
```

## docs/merchant-prerequisites

Base: `main`. [PR #70](https://github.com/Jdsb06/SELab_project/pull/70).

```sh
git push origin docs/merchant-prerequisites
gh pr create --draft --base main --head docs/merchant-prerequisites --title "docs(merchant): define prerequisite contract" --body-file /tmp/ledger-pr-bodies/docs-merchant-prerequisites.md
```

The PR body:

````markdown
## Summary

Define the local credential workflow, reserved authorization, atomic fee posting and linked refunds before implementing EXT-1 through EXT-4. Supersede the stale no-holds draft while preserving ADR 0010.

Stack base: `main`. Suggested owner A. Merge dependencies first and retain individual commits.

## Requirements and issue

EXT-1–EXT-4, SE-2, SE-3, SE-5; #38, #39, #40, #41. Merchant prerequisites for the later dashboard; EXT-5 through EXT-9 are separate work.

## Verification

Baseline make check: 186 passed, 95.60% coverage. Strict validators passed. Documentation links and help index checked.

## Commit help

- [Commit help](https://github.com/Jdsb06/SELab_project/blob/docs/merchant-prerequisites/docs/help/2026-11-27-02-docs-merchant-prerequisites.md)

## AI assistance

Codex inspected the approved baseline and drafted this change, tests and evidence. The user waived reading the unavailable brief/workflow PDFs for this prerequisite work. An independent human must review the financial decisions, demonstrate comprehension and author the AI-session and distilled brain notes. No vault files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome. Any applicable defect has a regression test.
- [ ] Money, provider, security, and append-only constraints were checked where applicable.
- [ ] A human authored all vault changes and this PR satisfies the scope of its stage.
````

## feat/merchant-credentials

Base: `docs/merchant-prerequisites`. [PR #71](https://github.com/Jdsb06/SELab_project/pull/71).

```sh
git push origin feat/merchant-credentials
gh pr create --draft --base docs/merchant-prerequisites --head feat/merchant-credentials --title "feat(merchant): add scoped credentials" --body-file /tmp/ledger-pr-bodies/feat-merchant-credentials.md
```

The PR body:

````markdown
## Summary

Provision and rotate merchant credentials locally, persist hashes, and expose authenticated profile and administrative key metadata routes. Disable extension routes by default and remove raw-key HTTP issuance.

Stack base: `docs/merchant-prerequisites`. Suggested owner A. Merge dependencies first and retain individual commits.

## Requirements and issue

EXT-1, NFR-3, SE-6; #38. Merchant prerequisites for the later dashboard; EXT-5 through EXT-9 are separate work.

## Verification

Red: missing configuration module. Green: make check, 201 passed, 95.67% coverage. Credential lifecycle, ownership, CLI secrecy, OpenAPI drift and core compatibility passed.

## Commit help

- [Commit help](https://github.com/Jdsb06/SELab_project/blob/feat/merchant-credentials/docs/help/2026-11-27-03-feat-merchant-credentials.md)

## AI assistance

Codex inspected the approved baseline and drafted this change, tests and evidence. The user waived reading the unavailable brief/workflow PDFs for this prerequisite work. An independent human must review the financial decisions, demonstrate comprehension and author the AI-session and distilled brain notes. No vault files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome. Any applicable defect has a regression test.
- [ ] Money, provider, security, and append-only constraints were checked where applicable.
- [ ] A human authored all vault changes and this PR satisfies the scope of its stage.
````

## feat/payment-authorization

Base: `feat/merchant-credentials`. [PR #72](https://github.com/Jdsb06/SELab_project/pull/72).

```sh
git push origin feat/payment-authorization
gh pr create --draft --base feat/merchant-credentials --head feat/payment-authorization --title "feat(payments): reserve funds before capture" --body-file /tmp/ledger-pr-bodies/feat-payment-authorization.md
```

The PR body:

````markdown
## Summary

Confirm a payment with a persisted 600-second authorization, protect its reserved funds from core debits, and capture or cancel atomically. Preserve exact replay across restart and protect live holds while payment routes are disabled.

Stack base: `feat/merchant-credentials`. Suggested owner B. Merge dependencies first and retain individual commits.

## Requirements and issue

EXT-2, FR-2–FR-5, NFR-2, SE-6; #39. Merchant prerequisites for the later dashboard; EXT-5 through EXT-9 are separate work.

## Verification

Red: missing PaymentService; retained migration-default regression reproduced before repair. Green: make check, 208 passed, 96.02% coverage. Expiry, competing holds, reservation protection, full-capture rules and injected rollback passed.

## Commit help

- [Commit help](https://github.com/Jdsb06/SELab_project/blob/feat/payment-authorization/docs/help/2026-11-27-04-feat-payment-authorization.md)

## AI assistance

Codex inspected the approved baseline and drafted this change, tests and evidence. The user waived reading the unavailable brief/workflow PDFs for this prerequisite work. An independent human must review the financial decisions, demonstrate comprehension and author the AI-session and distilled brain notes. No vault files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome. Any applicable defect has a regression test.
- [ ] Money, provider, security, and append-only constraints were checked where applicable.
- [ ] A human authored all vault changes and this PR satisfies the scope of its stage.
````

## feat/capture-fees

Base: `feat/payment-authorization`. [PR #73](https://github.com/Jdsb06/SELab_project/pull/73).

```sh
git push origin feat/capture-fees
gh pr create --draft --base feat/payment-authorization --head feat/capture-fees --title "feat(payments): post exact fees with capture" --body-file /tmp/ledger-pr-bodies/feat-capture-fees.md
```

The PR body:

````markdown
## Summary

Calculate configured basis-point fees using checked integer quotient/remainder arithmetic. Post payer, merchant and platform entries in one capture transaction, omit zero postings, and retain original fee results on replay.

Stack base: `feat/payment-authorization`. Suggested owner C. Merge dependencies first and retain individual commits.

## Requirements and issue

EXT-3, NFR-2, TQ-6; #40. Merchant prerequisites for the later dashboard; EXT-5 through EXT-9 are separate work.

## Verification

Red: missing fee module. Green: make check, 230 passed, 96.03% coverage. Hypothesis int64 checks, rounding boundaries, 100% fees, configuration validation and fee-account rollback passed.

## Commit help

- [Commit help](https://github.com/Jdsb06/SELab_project/blob/feat/capture-fees/docs/help/2026-11-27-05-feat-capture-fees.md)

## AI assistance

Codex inspected the approved baseline and drafted this change, tests and evidence. The user waived reading the unavailable brief/workflow PDFs for this prerequisite work. An independent human must review the financial decisions, demonstrate comprehension and author the AI-session and distilled brain notes. No vault files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome. Any applicable defect has a regression test.
- [ ] Money, provider, security, and append-only constraints were checked where applicable.
- [ ] A human authored all vault changes and this PR satisfies the scope of its stage.
````

## feat/payment-refunds

Base: `feat/capture-fees`. [PR #74](https://github.com/Jdsb06/SELab_project/pull/74).

```sh
git push origin feat/payment-refunds
gh pr create --draft --base feat/capture-fees --head feat/payment-refunds --title "feat(payments): append bounded linked refunds" --body-file /tmp/ledger-pr-bodies/feat-payment-refunds.md
```

The PR body:

````markdown
## Summary

Refund the original payer through new immutable postings and append-only capture links. Check ownership, current merchant funds and cumulative limits in the writer transaction; keep platform fees and replay original results.

Stack base: `feat/capture-fees`. Suggested owner D. Merge dependencies first and retain individual commits.

## Requirements and issue

EXT-4, NFR-2, NFR-4, SE-6; #41. Merchant prerequisites for the later dashboard; EXT-5 through EXT-9 are separate work.

## Verification

Red: lifecycle test reached capture then failed on the absent refund method. Green: make check, 234 passed, 96.06% coverage. Partial/full refunds, racing limits, persistent replay, ownership and injected link-failure rollback passed.

## Commit help

- [Commit help](https://github.com/Jdsb06/SELab_project/blob/feat/payment-refunds/docs/help/2026-11-27-06-feat-payment-refunds.md)

## AI assistance

Codex inspected the approved baseline and drafted this change, tests and evidence. The user waived reading the unavailable brief/workflow PDFs for this prerequisite work. An independent human must review the financial decisions, demonstrate comprehension and author the AI-session and distilled brain notes. No vault files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome. Any applicable defect has a regression test.
- [ ] Money, provider, security, and append-only constraints were checked where applicable.
- [ ] A human authored all vault changes and this PR satisfies the scope of its stage.
````

## test/merchant-acceptance

Base: `feat/payment-refunds`. [PR #75](https://github.com/Jdsb06/SELab_project/pull/75).

```sh
git push origin test/merchant-acceptance
gh pr create --draft --base feat/payment-refunds --head test/merchant-acceptance --title "test(merchant): verify real HTTP and restart acceptance" --body-file /tmp/ledger-pr-bodies/test-merchant-acceptance.md
```

The PR body:

````markdown
## Summary

Exercise EXT-1 through EXT-4 over real HTTP, local CLI commands, a fresh disposable database and server restarts. Verify reservation contention, fee capture, refund replay, reconciliation and extension-off core access.

Stack base: `feat/payment-refunds`. Suggested owner B. Merge dependencies first and retain individual commits.

## Requirements and issue

EXT-1–EXT-4, TQ-3, TQ-4, TQ-5, NFR-4; #38, #39, #40, #41. Merchant prerequisites for the later dashboard; EXT-5 through EXT-9 are separate work.

## Verification

Test-only acceptance evidence: make check passed 236 tests with 96.71% coverage; make build succeeded. The real HTTP workflow and companion payment integration suite passed 16 tests. Existing test-first red/green evidence is in the prerequisite commit help.

## Commit help

- [Commit help](https://github.com/Jdsb06/SELab_project/blob/test/merchant-acceptance/docs/help/2026-11-27-07-test-merchant-acceptance.md)

## AI assistance

Codex inspected the approved baseline and drafted this change, tests and evidence. The user waived reading the unavailable brief/workflow PDFs for this prerequisite work. An independent human must review the financial decisions, demonstrate comprehension and author the AI-session and distilled brain notes. No vault files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome. Any applicable defect has a regression test.
- [ ] Money, provider, security, and append-only constraints were checked where applicable.
- [ ] A human authored all vault changes and this PR satisfies the scope of its stage.
````

## docs/merchant-handoff

Base: `test/merchant-acceptance`. [Handoff PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Adocs%2Fmerchant-handoff).

```sh
git push origin docs/merchant-handoff
gh pr create --draft --base test/merchant-acceptance --head docs/merchant-handoff --title "docs(merchant): publish guide and prerequisite handoff" --body-file /tmp/ledger-pr-bodies/docs-merchant-handoff.md
```

The PR body:

````markdown
## Summary

Publish the local merchant guide, requirement/test/PR traceability, complete seven-commit handoff, exact Git commands and PR descriptions. Document retained-fee refunds, live holds while routes are disabled, remaining dashboard work and human evidence obligations.

Stack base: `test/merchant-acceptance`. Suggested owner C. Merge dependencies first and retain individual commits.

## Requirements and issue

EXT-1–EXT-4, TQ-3, TQ-4, TQ-5, NFR-4; #38, #39, #40, #41. Merchant prerequisites for the later dashboard; EXT-5 through EXT-9 are separate work.

## Verification

- `make check`: 236 passed with 96.71% coverage; Ruff and strict mypy passed on the unchanged implementation.
- `make build`, core `simulate-transfer` and `local-check`, both strict validators, Gitleaks and pip-audit passed.
- Documentation links, help/index and all commit subjects validated. Full hosted CI is required on the final head, including Docker/image smoke; the local Docker daemon was unavailable.

## Commit help

- [Commit help](https://github.com/Jdsb06/SELab_project/blob/docs/merchant-handoff/docs/help/2026-11-27-08-docs-merchant-handoff.md)

## AI assistance

Codex inspected the approved baseline and drafted this change, tests and evidence. The user waived reading the unavailable brief/workflow PDFs for this prerequisite work. An independent human must review the financial decisions, demonstrate comprehension and author the AI-session and distilled brain notes. No vault files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome. Any applicable defect has a regression test.
- [ ] Money, provider, security, and append-only constraints were checked where applicable.
- [ ] A human authored all vault changes and this PR satisfies the scope of its stage.
````

## Draft documentation formatting correction

Hosted Ruff also formats Python snippets inside Markdown. After CI identified
the unformatted guide example, the snippet was formatted and the full gate
rerun. Only the unreviewed final documentation commit was replaced; its one
new help file remained part of that commit. The remote update used an explicit
lease so another person's branch update could not be overwritten:

```sh
.venv/bin/python -m ruff format docs/user-guide-merchants.md
make check
git add docs
git commit --amend --no-edit
git push --force-with-lease=refs/heads/docs/merchant-handoff:b881852432b2bf9cf302f3b6aea9126c1f6263a5 origin docs/merchant-handoff
```
