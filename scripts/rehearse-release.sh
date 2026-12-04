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
history=$(GITHUB_REF=refs/tags/v1.0.0 PR_BASE_SHA= PR_HEAD_SHA= bash scripts/ci-revision.sh)
.venv/bin/python -m tools.check_help --revision "$history" --release-history
.venv/bin/python -m tools.new_help --check-index
.venv/bin/python -m tools.commitlint --revision "$history" --release-history
make fe-setup
make check
.venv/bin/python -m tools.check_traceability
.venv/bin/python skills/local-check/scripts/run.py --dashboard
.venv/bin/python skills/simulate-transfer/scripts/run.py
.venv/bin/python skills/simulate-transfer/scripts/run.py --stripe-flow
bash scripts/release.sh --dry-run v1.0.0
test -z "$(git status --porcelain)"
printf 'PASS v1.0.0 clean-clone rehearsal\n'
