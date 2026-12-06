#!/usr/bin/env bash
# Group the reuse runs by cache saver and show the Gradle time spread. Offline: reads evidence/runs.tsv.
set -euo pipefail
exec python3 "$(dirname "$0")/groups.py" "$@"
