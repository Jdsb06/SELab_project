# Runtime image packages

```text
Dockerfile | 6 +++++-
 1 file changed, 5 insertions(+), 1 deletion(-)
```

## 1. What changed

Refresh installed runtime image OS packages during the build and remove unused setuptools after installing the application.

## 2. Why

The candidate image scan found remediation available for some base packages, including libzstd, and an obsolete setuptools distribution.

## 3. How it works

The Docker build applies available stable package updates, discards package index files, installs the Hatch-built application, and removes setuptools from the shipped runtime.

## 4. How it was verified

The previous hosted image scan is the baseline. The new hosted Docker job builds, runs smoke and HTTP e2e tests, and generates a new CycloneDX report.

## 5. Risks, edge cases, and what could break

The Debian image checks independently for remaining findings. OS advisories without an available vendor package fix still require release review.

## 6. Rollback / how to revert safely

Revert the runtime package changes to restore default base-image packages if a compatibility regression occurs. SQLite data is unaffected.

## 7. Traceability row

NFR-3 and TQ-8 → [#8](https://github.com/Jdsb06/SELab_project/issues/8) → [image baseline](https://github.com/Jdsb06/SELab_project/actions/runs/46150068072) → Docker smoke → PENDING-HUMAN: Review retained advisories.

## 8. Suggested owner and Conventional Commit message

Suggested owner D. fix(build): refresh runtime image packages.
