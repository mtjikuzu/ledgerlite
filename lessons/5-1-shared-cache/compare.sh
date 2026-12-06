#!/usr/bin/env bash
# Before and after table for lesson 5.1. Usage: compare.sh BROKEN_RUNS FIXED_RUNS
set -euo pipefail
cd "$(dirname "$0")" && exec python3 compare.py "$@"
