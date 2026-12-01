# scripts

Producer code. The scripts read private/data/agentic_search_sessions.tsv and refuse to overwrite their output; run_extension.py also checks the data hash and the seal first.

- common.py: data path, hash check, loading and session grouping.
- baseline.py: the paper's Section 3 and 5 log statistics, written to results/baseline.json.
- baseline_units.py: counts exact query strings to settle the spectrum unit; writes results/baseline-units.json (not run yet).
- power_check.py: development-slice precision check on bucket 0, written to results/power-check.json.
- analysis.py: near-duplicate flags, per-session d and the bootstrap.
- run_extension.py `<run-name>`: the sealed extension run; writes results/`<run-name>`/.
- preseal.sh: runs baseline.py, then power_check.py, logging each to results/logs/; used once before the seal.

run_extension.py, analysis.py and common.py are sealed with PROTOCOL.md; do not edit them.
