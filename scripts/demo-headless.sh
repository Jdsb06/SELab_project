#!/usr/bin/env bash
set -euo pipefail

compose=(docker compose --project-name ledger-day7-demo --file tests/e2e/compose.day7.yml)
cleanup() {
  result=$?
  if ((result)); then
    "${compose[@]}" logs --no-color
  fi
  "${compose[@]}" down --volumes
  return "$result"
}
trap cleanup EXIT
"${compose[@]}" build ledger
"${compose[@]}" up --wait --wait-timeout 60
curl --fail --silent --show-error --max-time 5 http://127.0.0.1:18000/health
.venv/bin/python skills/simulate-transfer/scripts/run.py --stripe-flow
.venv/bin/python skills/local-check/scripts/run.py --dashboard
LEDGER_E2E_BASE_URL=http://127.0.0.1:18011 npm --prefix frontend run e2e
