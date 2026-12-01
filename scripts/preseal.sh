#!/bin/sh
# Runs the baseline, then the development-slice power check, logging each.
PKG="$(cd "$(dirname "$0")/.." && pwd)"
PY="$PKG/environment/.venv/bin/python"
"$PY" "$PKG/scripts/baseline.py" > "$PKG/results/logs/baseline.log" 2>&1
echo "baseline_rc=$?" >> "$PKG/results/logs/baseline.log"
"$PY" "$PKG/scripts/power_check.py" > "$PKG/results/logs/power-check.log" 2>&1
echo "power_rc=$?" >> "$PKG/results/logs/power-check.log"
