#!/usr/bin/env bash
# The checks, run on your own machine before any push (no paid CI is used).
set -euo pipefail
cd "$(dirname "$0")/.."
python -m ruff check .
python -m pytest -q
echo "ci: passed with $(python --version 2>&1)"
