#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 1 ]]; then
  printf 'Usage: %s IMAGE\n' "$0" >&2
  exit 2
fi
container=$(docker run --detach --publish 127.0.0.1::8000 "$1")
trap 'docker rm --force "$container" >/dev/null 2>&1 || true' EXIT
address=$(docker port "$container" 8000/tcp)
for ((attempt=1; attempt<=20; attempt++)); do
  if body=$(curl --fail --max-time 2 --silent "http://$address/health") &&
    [[ $body == '{"status":"ok"}' ]]; then
    wallet=$(curl --fail --max-time 3 --silent --show-error \
      -H 'Content-Type: application/json' -d '{"currency":"INR"}' "http://$address/v1/wallets")
    wallet_id=$(python3 -c 'import json,sys; wallet=json.load(sys.stdin); assert wallet["balance"] == 0; print(wallet["id"])' <<<"$wallet")
    actual=$(curl --fail --max-time 3 --silent --show-error "http://$address/v1/wallets/$wallet_id")
    [[ "$wallet" == "$actual" ]]
    printf 'Image health and SQLite wallet smoke passed.\n'
    exit 0
  fi
  sleep 1
done
docker logs "$container" >&2
printf 'Image did not return the expected health response.\n' >&2
exit 1
