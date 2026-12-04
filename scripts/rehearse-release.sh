#!/usr/bin/env bash
set -euo pipefail

if (( $# > 1 )); then
  printf 'Usage: %s [commit-or-branch]\n' "$0" >&2
  exit 2
fi
source_repo=$(git rev-parse --show-toplevel)
revision=$(git rev-parse --verify --end-of-options "${1:-HEAD}^{commit}")
rehearsal=$(mktemp -d "${TMPDIR:-/tmp}/ledger-release.XXXXXXXX")
trap 'rm -rf -- "$rehearsal"' EXIT

git clone --quiet --no-local --no-checkout "$source_repo" "$rehearsal/checkout"
git -C "$rehearsal/checkout" checkout --quiet --detach "$revision"
cd "$rehearsal/checkout"
test -z "$(git status --porcelain)"
printf 'Rehearsing commit %s\n' "$revision"
make setup
version=$(.venv/bin/python -c 'import tomllib; from pathlib import Path; print(tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"])')
tag="v$version"
history=$(GITHUB_REF="refs/tags/$tag" PR_BASE_SHA= PR_HEAD_SHA= bash scripts/ci-revision.sh)
.venv/bin/python -m tools.check_help --revision "$history" --release-history
.venv/bin/python -m tools.new_help --check-index
.venv/bin/python -m tools.commitlint --revision "$history" --release-history
make fe-setup
make check
.venv/bin/python -m tools.check_traceability
.venv/bin/python skills/local-check/scripts/run.py --dashboard
.venv/bin/python skills/simulate-transfer/scripts/run.py
.venv/bin/python skills/simulate-transfer/scripts/run.py --stripe-flow
if published=$(git rev-parse --verify --quiet "refs/tags/${tag}^{commit}") &&
  [[ $published != "$revision" ]]; then
  git merge-base --is-ancestor "$published" "$revision"
  printf '%s is already published from %s. The release dry run applies to a new version.\n' "$tag" "$published"
else
  bash scripts/release.sh --dry-run "$tag"
fi
test -z "$(git status --porcelain)"
printf 'PASS %s clean-clone rehearsal\n' "$tag"
