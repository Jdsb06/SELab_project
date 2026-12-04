# Days one through six release verification

```text
docs/testing/release-verification.md | 67 ++++++++++++++++++++++++++++++++++++
 1 file changed, 67 insertions(+)
```

## 1. What changed

Added the [v1.0.0 verification report](../testing/release-verification.md) and
updated the help index. The report records the exact merged SHA, commands,
coverage, hosted workflows, CI image identity and advisory disposition inputs.

## 2. Why

SE-5, SE-7 and TQ-5 need reproducible evidence for the exact candidate in the
Stage 4 release review. An earlier closeout scan and a green smoke check alone
cannot establish the current image’s advisory status, especially when the
scanner is configured to exit successfully even with findings.

## 3. How it works

Start at the pinned main SHA. Reproduce the local gates and match that SHA
against the two hosted runs. Open the backend run’s SBOM, verify its image
ID and checksum, and count each advisory ID at its highest reported rating.
Compare Debian packages with Trixie’s tracker and Python packaging metadata
with maintainer sources before recording the team’s release disposition.

## 4. How it was verified

`make check` passed 253 backend tests at 94.10% coverage and 16 frontend unit
tests. `bash scripts/release.sh --dry-run v1.0.0` exited 0 and left no release
directory. Both strict validators exited 0. The supplemental arithmetic and
seed suite passed 13 tests, and the disposable wallet had one funding effect.
The document renderer and help checks validate the new evidence file and index.

## 5. Risks, edge cases, and what could break

The local machine had no running Docker daemon. Hosted smoke and the SBOM
provide image evidence. Advisory status and base image contents may change
between runs, so the reviewer should recheck the exact image at tag time.
The SBOM does not distinguish the file location of the setuptools entry.

## 6. Rollback / how to revert safely

Revert the commit to remove the report and index entry. Regenerate the index if
later help changes cause a conflict. This commit performs no runtime change and
creates no release tag.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| TQ-5, SE-5, SE-7 | [#59 Stage 4 walkthrough](https://github.com/Jdsb06/SELab_project/issues/59) | [Release verification draft](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Adocs%2Fdays-1-6-release-verification-2026-12-02) | `make check` and the [exact-SHA hosted CI](https://github.com/Jdsb06/SELab_project/actions/runs/46662142853) | [local-check](../../skills/local-check/SKILL.md) | [[resources/protected-branches-release-evidence]] |

## 8. Suggested owner and Conventional Commit message

Suggested owner A (Ayush), with an independent teammate responsible for review.
Commit `docs(release): record v1.0.0 verification evidence`.
