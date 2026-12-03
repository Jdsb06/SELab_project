#!/usr/bin/env bash
set -euo pipefail

runs=${1:-20}
if [[ ! $runs =~ ^[1-9][0-9]*$ ]]; then
  printf 'The number of test runs must be positive.\n' >&2
  exit 2
fi
python=${VENV:-.venv}/bin/python
folder=${SOAK_RESULTS_DIR:-dist/soak}
mkdir -p "$folder"
for ((attempt=1; attempt<=runs; attempt++)); do
  seed=$((7000 + attempt))
  printf 'Run %d of %d, seed %d\n' "$attempt" "$runs" "$seed"
  "$python" -m pytest -q -n 2 --randomly-seed="$seed" --hypothesis-seed="$seed" \
    --junitxml="$folder/run-$attempt.xml"
done
