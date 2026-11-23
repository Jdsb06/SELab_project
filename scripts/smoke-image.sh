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
    printf 'Image health check passed.\n'
    exit 0
  fi
  sleep 1
done
docker logs "$container" >&2
printf 'Image did not return the expected health response.\n' >&2
exit 1
