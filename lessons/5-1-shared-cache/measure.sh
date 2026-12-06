#!/usr/bin/env bash
# Print the lesson 5.1 table for a list of workflow runs.
# Usage: measure.sh RUNS_FILE   (one "run_id label" pair per line)
# Reads only the GitHub API and job logs through the gh CLI. Prints no tokens.
set -euo pipefail
exec python3 "$(dirname "$0")/measure.py" "$@"
