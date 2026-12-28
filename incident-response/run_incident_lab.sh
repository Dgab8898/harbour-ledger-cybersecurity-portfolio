#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
"$PYTHON" run_scenario.py
"$PYTHON" -m unittest discover -s tests -v
