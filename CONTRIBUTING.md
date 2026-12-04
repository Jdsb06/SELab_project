# Contributing

Use trunk-based development. Open a GitHub issue with a requirement ID,
acceptance criteria, stage and owner. Work on a short-lived `feat/`, `fix/`,
`docs/`, `ci/`, `test/` or `chore/` branch. Stacked branches are appropriate when
one reviewable change depends on another. Create each PR against the branch
containing its immediate dependency, with the first PR targeting `main`.

Use a failing test first when changing executable behavior. Keep a regression
test for each significant defect. Run `make check` and `make build`. Run
`actionlint` for workflow changes. For a skill or vault change, run both
validators in strict mode before stage submission and record the skill
evaluation in `docs/testing/`.

Stage the implementation, then generate and fill its help file.

```sh
git add <changed-paths>
make help-new HELP_ARGS='feat short-change'
git add docs/help
.venv/bin/python -m tools.check_help --staged
.venv/bin/pre-commit install
git commit -m 'feat(scope): describe the change'
```

Maintain one new help file per non-merge commit. Each change in
`docs/help/README.md` simply refreshes the index. Use the PR template to link the
issue, help, tests, skills and disclosures. Dependabot proposals still need
per-commit evidence. A teammate can copy the proposed patch to a team branch
with `git cherry-pick --no-commit <dependabot-commit>`, add a help file, then
open a reviewed PR that links the proposal.

## Review and merge

Require a PR, at least one independent human approval, and all ten CI checks
on `main`. Restrict direct pushes, force-pushes and deletion. Every reviewer
should be able to explain the changes live. Confirm each listed code owner has
repository write access.

Preserve individually reviewed commits when merging stacks. A merge commit
retains the evidence trail. If the team chooses a history rewrite, validate
each resulting non-merge commit and retarget dependent branches before review.
Keep the Stage 1 CI and governance PRs under manual review until the GitHub
checks are registered and can be required.

## Release

Run the dry run from a clean, reviewed revision of `main` after its required
checks pass. Use the tag that matches the `[project]` version in
`pyproject.toml`. For release 1.0.0:

```sh
bash scripts/release.sh --dry-run v1.0.0
```

The dry run prints the changelog and planned artifact paths. Use the
[release rehearsal](scripts/rehearse-release.sh) to check the tag's full
commit history and run the tests and skills in a clean clone. Check the
version and changelog, confirm the reviewed commit and hosted release
evidence, and verify that the tag is available. The human release owner
creates and pushes the protected tag.

```sh
git fetch origin main --tags
git rev-parse HEAD origin/main
git ls-remote --tags origin refs/tags/v1.0.0
git tag -a v1.0.0 -m "Release v1.0.0" HEAD
git push origin refs/tags/v1.0.0
```

Before tagging, confirm both printed commit IDs match the reviewed release
commit and the remote tag lookup returned no match. An existing tag needs
release-owner review before proceeding.

The [release workflow](.github/workflows/release.yml) verifies that the tagged
commit is on `main`, runs the required checks, builds and smoke-tests the
image, pushes it to GHCR, and attaches the wheel and changelog to the GitHub
release. Record the workflow result, attached filenames and image digest for
the exact tag.
