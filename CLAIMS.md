# Claims

Every sentence and number intended for the site or the email, with its evidence label and source. Values are from results/extension-main/summary.json unless noted.

## C1

In 24,512 sessions of length 10, 38.87% of early adjacent query pairs (28,587 of 73,536) were near-duplicates, against 35.67% of late pairs (26,234 of 73,536).

- Label: actual local execution
- Evidence: results/extension-main/summary.json#/sessions, results/extension-main/summary.json#/mechanism_exact_share/early_near_pairs, results/extension-main/summary.json#/mechanism_exact_share/late_near_pairs
- Display values: 24,512, 10, 38.87%, 28,587, 73,536, 35.67%, 26,234

## C2

The mean late minus early difference is -3.20 pp, with a 95% session bootstrap interval of -3.70 to -2.68 pp.

- Label: actual local execution
- Evidence: results/extension-main/summary.json#/primary_late_minus_early/mean, results/extension-main/summary.json#/primary_late_minus_early/ci95
- Display values: -3.20, 95%, -3.70, -2.68

## C3

The registered hypothesis that repetition rises late in a session is not supported; the registered verdict rule returns opposite.

- Label: actual local execution
- Evidence: results/extension-main/summary.json#/verdict, PROTOCOL.md
- Display values: none

## C4

With each session's queries shuffled, the mean difference is -0.18 pp, interval -0.60 to +0.21 pp, which contains 0.

- Label: actual local execution
- Evidence: results/extension-main/summary.json#/control_shuffled/mean, results/extension-main/summary.json#/control_shuffled/ci95
- Display values: -0.18, -0.60, +0.21, 0

## C5

The interval half width is 0.510 pp against a registered floor of 0.5 pp, so the result is inconclusive on precision.

- Label: actual local execution
- Evidence: results/extension-main/summary.json#/primary_late_minus_early/ci95, PROTOCOL.md, results/power-check.json#/half_width_pp_target
- Display values: 0.510, 0.5

## C6

13,104 of 24,512 sessions (53.46%) had a nonzero difference.

- Label: actual local execution
- Evidence: results/extension-main/summary.json#/discordant_sessions, results/extension-main/summary.json#/sessions
- Display values: 13,104, 24,512, 53.46%

## C7

Among near-duplicate pairs, the exact-repeat share was 75.37% early and 73.06% late, lower late, against the retry mechanism.

- Label: actual local execution
- Evidence: results/extension-main/summary.json#/mechanism_exact_share/early, results/extension-main/summary.json#/mechanism_exact_share/late
- Display values: 75.37%, 73.06%

## C8

The released file has 14,343,494 requests and 3,988,662 sessions, within 1% of the paper's 14.44M and 3.97M; 47.79% of sessions hold one query, against 47.77% in the paper.

- Label: released-output replay
- Evidence: results/baseline.json#/rows, results/baseline.json#/sessions, results/baseline.json#/dev_single_query_pct, BASELINE_FIDELITY.md
- Display values: 14,343,494, 3,988,662, 1%, 14.44M, 3.97M, 47.79%, 47.77%

## C9

Within-session intervals of 0 to 10 s were 60.64% against the paper's 56.12%, intervals under 60 s 90.28% against 89.21%, and sessions varying K 0.67% against 1.35%; these are recorded as release drift.

- Label: released-output replay
- Evidence: results/baseline.json#/dev_interval_0_10s_pct, results/baseline.json#/dev_interval_lt60s_pct, results/baseline.json#/dev_sessions_vary_k_pct, BASELINE_FIDELITY.md
- Display values: 0, 10, 60.64%, 56.12%, 60, 90.28%, 89.21%, 0.67%, 1.35%

## C10

A separately written validator recomputed every reported value from the raw file, passed 24 of 24 checks and rejected 7 of 7 corrupted results.

- Label: separately implemented local validation
- Evidence: results/extension-main-validation.json#/passed, results/extension-main-validation.json#/checks, results/extension-main-validation.json#/corruption_tests
- Display values: 24, 7

## C11

A clean rerun into a new directory matched the first run on 14 of 14 compared fields, with 0 differences.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/compared, results/rerun.json#/differences
- Display values: 14, 0

## C12

The paper's rising Repetition share by step (42.68% by step 9 for Declarative sessions) pools sessions of different lengths and uses LLM labels; this study holds length at 10 and uses one lexical measure, so the two answer different questions.

- Label: proposed
- Evidence: SOURCES.md, GAP.md, PROTOCOL.md
- Display values: 42.68%, 9, 10

## C13

The development slice, bucket 0 with 633 length-10 sessions excluded from the cohort, showed -4.845 pp before the seal; the hypothesis was not changed after that.

- Label: authored diagnostic
- Evidence: results/power-check.json#/dev_mean_diff_pp, results/power-check.json#/dev_sessions_L, PROTOCOL.md
- Display values: 0, 633, 10, -4.845
