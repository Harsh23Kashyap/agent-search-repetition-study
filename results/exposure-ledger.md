# Exposure ledger

What each pre-seal step looked at, so the evaluation cohort stays unseen for the endpoint.

| When | Script | Rows touched | What was computed | Endpoint exposed |
|---|---|---|---|---|
| 2026-12-01 | head of the TSV (first 2,500 bytes) | about 25 rows | column check by eye | no |
| 2026-12-01 | scripts/baseline.py | all rows for totals and exact-string query counts; bucket 0 only for session, interval and K statistics | Section 3 and 5 aggregates | no: no query-pair similarity outside bucket 0 |
| 2026-12-01 | scripts/power_check.py | bucket 0 only for the endpoint statistic; all rows only to count sessions of length 10 per bucket | spread of the late minus early difference, pooled by-step near-duplicate rate on bucket 0 | bucket 0 only, which is excluded from the evaluation cohort |
| 2026-12-01 | scripts/baseline_units.py | all rows, query column only | exact-string counts per request and per distinct string | no |
| 2026-12-01 | results/power-check.json read during design | bucket 0 | endpoint statistic on the development slice: -4.845 pp, 633 sessions | bucket 0 only |
