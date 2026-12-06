#!/usr/bin/env bash
# Print cache lines (job: message) from an archived log. Usage: cachelines.sh RUN_ID [REGEX]
set -euo pipefail
exec python3 "$(dirname "$0")/cachelines.py" "$@"
