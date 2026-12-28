#!/usr/bin/env bash
# Run from any directory; all outputs stay in this local project.
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
mkdir -p data results
"$PYTHON" scripts/generate_captures.py
"$PYTHON" scripts/analyze_captures.py
"$PYTHON" scripts/simulate_network.py
for case in baseline busy; do
    awk -f scripts/rtt.awk "data/trace_${case}.csv" > "results/rtt_${case}.csv"
    awk -f scripts/rtt_summary.awk "results/rtt_${case}.csv" > "results/rtt_summary_${case}.csv"
done
"$PYTHON" scripts/plot_results.py
"$PYTHON" -m unittest discover -s tests -v
