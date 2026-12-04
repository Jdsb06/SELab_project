#!/usr/bin/env bash
set -euo pipefail

if [[ -n ${PR_BASE_SHA:-} && -n ${PR_HEAD_SHA:-} ]]; then
  printf '%s..%s\n' "$PR_BASE_SHA" "$PR_HEAD_SHA"
elif [[ ${GITHUB_REF:-} != refs/tags/* && ${GITHUB_REF:-} != refs/heads/main ]] &&
  git show-ref --verify --quiet refs/remotes/origin/main; then
  # A topic push can merge main, but only the topic commits are under review.
  printf 'origin/main..HEAD\n'
elif [[ ${GITHUB_REF:-} != refs/tags/* ]] && [[ -n ${PUSH_BEFORE_SHA:-} ]] &&
  git cat-file -e "${PUSH_BEFORE_SHA}^{commit}" 2>/dev/null; then
  printf '%s..HEAD\n' "$PUSH_BEFORE_SHA"
else
  # The first indexed help file marks the start of the Day 1 commit policy.
  # This permits a pre-policy README-only GitHub initialization commit.
  first=$(git log --reverse --diff-filter=A --format=%H HEAD -- docs/help/README.md | sed -n '1p')
  if [[ -z $first ]]; then
    printf 'Cannot locate the beginning of the help policy.\n' >&2
    exit 1
  fi
  if git rev-parse --verify --quiet "${first}^" >/dev/null; then
    printf '%s^..HEAD\n' "$first"
  else
    printf 'HEAD\n'
  fi
fi
