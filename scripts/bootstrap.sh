#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python_bin="${PAPERPROOF_PYTHON:-.venv/bin/python}"
if [[ ! -f datasets/synthetic/manifest.csv ]]; then
  "$python_bin" scripts/generate_demo.py
fi
if ! "$python_bin" -c 'from paperproof.experiments import load_calibration; raise SystemExit(not bool(load_calibration("demo")))' ; then
  "$python_bin" scripts/run_experiment.py --mode demo
fi
"$python_bin" scripts/seed.py
