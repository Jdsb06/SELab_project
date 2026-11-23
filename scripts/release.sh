#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 2 || ( $1 != --dry-run && $1 != --prepare ) ]]; then
  printf 'Usage: %s {--dry-run|--prepare} vMAJOR.MINOR.PATCH\n' "$0" >&2
  exit 2
fi
mode=$1
tag=$2
cd "$(git rev-parse --show-toplevel)"
python="${VENV:-.venv}/bin/python"
notes=$("$python" -m tools.changelog --tag "$tag")
version=$("$python" -c 'import tomllib; from pathlib import Path; print(tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"])')
if [[ $tag != "v$version" ]]; then
  printf 'Tag %s does not match project version %s.\n' "$tag" "$version" >&2
  exit 1
fi
if tagged_commit=$(git rev-parse --verify --quiet "refs/tags/${tag}^{commit}") &&
  [[ $tagged_commit != "$(git rev-parse HEAD)" ]]; then
  printf 'Tag %s points to a different commit.\n' "$tag" >&2
  exit 1
fi
output="dist/$tag"
image="financial-ledger:$tag"
if [[ $mode == --dry-run ]]; then
  printf 'Would build a wheel and smoke-test %s.\n' "$image"
  printf 'Would write %s/CHANGELOG.md and %s/image.tar.\n\n%s\n' "$output" "$output" "$notes"
  exit 0
fi
if [[ -n $(git status --porcelain) ]]; then
  printf 'The release must be prepared from a clean checkout.\n' >&2
  exit 1
fi
mkdir -p "$output"
"$python" -m build --wheel --outdir "$output"
docker build --pull --tag "$image" \
  --label "org.opencontainers.image.source=${GITHUB_SERVER_URL:-https://github.com}/${GITHUB_REPOSITORY:-Jdsb06/SELab_project}" .
bash scripts/smoke-image.sh "$image"
docker save --output "$output/image.tar" "$image"
printf '%s\n' "$notes" > "$output/CHANGELOG.md"
