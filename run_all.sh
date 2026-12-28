#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bash run_lab.sh
bash incident-response/run_incident_lab.sh
