#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || {
  echo "Run this script from inside an AETHER-FORGE git checkout." >&2
  exit 2
}
cd "$ROOT"

EXPECTED=63
CONFIGURED="$(git config --file .gitmodules --get-regexp '^submodule\\..*\\.path$' | wc -l | tr -d ' ')"
if [[ "$CONFIGURED" != "$EXPECTED" ]]; then
  echo "Expected $EXPECTED engine submodules, found $CONFIGURED." >&2
  exit 3
fi

JOBS="${AETHER_ENGINE_JOBS:-4}"
if ! [[ "$JOBS" =~ ^[1-9][0-9]*$ ]]; then
  echo "AETHER_ENGINE_JOBS must be a positive integer." >&2
  exit 4
fi

git submodule sync --recursive
git submodule update --init --recursive --jobs "$JOBS"

STATUS="$(git submodule status --recursive)"
ACTUAL="$(printf '%s\\n' "$STATUS" | sed '/^$/d' | wc -l | tr -d ' ')"
if [[ "$ACTUAL" -lt "$EXPECTED" ]]; then
  echo "Only $ACTUAL of $EXPECTED top-level engine submodules were materialized." >&2
  exit 5
fi

if printf '%s\\n' "$STATUS" | grep -Eq '^[-+U]'; then
  echo "One or more submodules are not at their pinned commit or have conflicts." >&2
  printf '%s\\n' "$STATUS" >&2
  exit 6
fi

echo "All $EXPECTED engine source repositories are checked out at their pinned commits."
if command -v git-lfs >/dev/null 2>&1; then
  echo "Git LFS is available. Run 'git submodule foreach --recursive git lfs pull' to materialize LFS objects."
else
  echo "Git LFS is not installed; repositories that use LFS may contain pointer files."
fi
