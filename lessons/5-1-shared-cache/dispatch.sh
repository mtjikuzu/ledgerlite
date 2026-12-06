#!/usr/bin/env bash
# Start the ci workflow on a branch and print the new run ID once GitHub has created it.
# Usage: dispatch.sh BRANCH
set -euo pipefail
branch=$1
before=$(gh run list -b "$branch" -w ci.yml -L 1 --json databaseId -q '.[0].databaseId // 0')
gh workflow run ci.yml --ref "$branch" >/dev/null
for _ in $(seq 1 60); do
  id=$(gh run list -b "$branch" -w ci.yml -L 1 --json databaseId -q '.[0].databaseId // 0')
  if [ "$id" != "$before" ]; then echo "$id"; exit 0; fi
  sleep 2
done
echo "no new run after 120 s" >&2; exit 1
