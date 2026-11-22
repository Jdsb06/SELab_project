# Release pipeline

```text
.github/workflows/release.yml | 89 +++++++++++++++++++++++++++++++++++++++++++
 scripts/release.sh            | 40 +++++++++++++++++++
 tests/unit/test_changelog.py  | 38 ++++++++++++++++++
 tools/changelog.py            | 70 ++++++++++++++++++++++++++++++++++
 4 files changed, 237 insertions(+)
```

## 1. What changed

Added the reusable-CI tag workflow, local release script, changelog generator, and Git-based tests for changelog ranges. The release builds a Python wheel and Docker archive, attaches the wheel and CHANGELOG.md to a GitHub Release, and publishes the smoke-tested image to GHCR.

## 2. Why

SRS §6.4 and NFR-6 require reproducible release evidence. Rebuilding inside the publishing job could send a different image from the smoke test. The workflow transfers the already tested image, and separates package publishing from release publication so each job gets only the required write permission.

## 3. How it works

A version tag runs the full CI workflow first. The release build verifies that the tagged commit is on main and that the tag matches the project version. It groups Conventional Commit summaries after the preceding reachable release, builds a wheel, builds and smoke-tests Docker, and uploads the resulting artifacts. Publisher jobs consume those artifacts.

## 4. How it was verified

Run `actionlint`, `make check`, `make build` and `bash scripts/release.sh --dry-run v0.1.0`. For a local artifact run on a clean checkout, use `bash scripts/release.sh --prepare v0.1.0`. The changelog tests cover first releases, previous tags, invalid versions, and breaking subjects.

## 5. Risks, edge cases, and what could break

The tag and package version must match. Registry permission or an existing GHCR package can prevent publication after the build. A failed final GitHub Release can leave a published image, so inspect prior job outputs before retrying. Production deployment is outside the release flow.

## 6. Rollback / how to revert safely

Revert the workflow on the protected branch if publisher configuration fails. If the package and release already exist, preserve published version history and issue a new tagged patch with the approved fix. Avoid retagging a version teammates may already have consumed.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| NFR-6, SE-5 | [#11](https://github.com/Jdsb06/SELab_project/issues/11), [#29](https://github.com/Jdsb06/SELab_project/issues/29) | [Day 1 PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Aci%2Frelease-pipeline) | tests/unit/test_changelog.py, release dry run and image smoke | local-check (Stage 2) | PENDING-HUMAN: Capture release tag, artifact provenance and GHCR evidence. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A can show the tag-to-image flow and the output boundaries. Commit message `cd: publish verified release artifacts`.
