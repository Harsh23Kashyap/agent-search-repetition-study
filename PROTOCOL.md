# Protocol: composition-controlled repetition in released agent search sessions

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal`. The baseline (results/baseline.json) and the development-slice power check (results/power-check.json) ran before the seal on bucket 0 only. On that slice the endpoint was already seen: mean late minus early difference -4.845 pp over 633 sessions of length 10. That slice is excluded from the evaluation cohort, and the hypothesis below is registered as first written in IDEAS.md, not changed after seeing it.

## Question

In the released DeepResearchGym agent search logs (arXiv 2601.17617v3), does the rate of near-duplicate adjacent queries change from the start to the end of a session when session length is held fixed?

## Hypothesis

Mechanism: an agent that gets weak results reissues nearly the same query, and each failed retry makes another more likely. Prediction: in sessions of length 10, the per-session near-duplicate rate over the last three adjacent pairs (pairs 7, 8, 9) exceeds the rate over the first three (pairs 1, 2, 3).

## Data

Hugging Face `cx-cmu/deepresearchgym-agentic-search-logs`, commit 185a4bfff3532b9f98b2578ba4534f50a37ae17f, agentic_search_sessions.tsv, sha256 38b5613f4241d19edefc7fb131a4f374fe4d976604ead6189986ab38a430002a, CC BY 4.0. 14,343,494 rows, 3,988,662 sessions. Loaded with csv.QUOTE_MINIMAL. The runner refuses to start if the hash differs.

## Evaluation cohort

- Bucket rule: int(sha256(session_id)[:8], 16) mod 100. Bucket 0 is the development slice, used before the seal. The evaluation cohort is buckets 1 to 38 (38 of 100), restricted to sessions with session_len 10 and exactly 10 rows.
- Expected size: 38 x 649.7 = about 24,700 sessions (649.7 is the mean count of length-10 sessions per bucket over all 100 buckets, 64,972 in total).
- Why 38: the precision floor below needs 24,007 sessions. 37 buckets give 24,039 in expectation, a surplus of 32, which is smaller than the spread of a 37-bucket total (about 155 sessions if bucket counts vary like Poisson counts), so 37 could fall short. 38 is the smallest count with a surplus of several spreads. Buckets 39 to 99 stay unseen for later replication.

## Methods

For each session, order rows by query_id. For each of the 9 adjacent pairs compute Jaccard similarity over sets of lowercased word tokens (regex \w+, Unicode); two empty sets score 1.0. A pair is a near-duplicate when Jaccard is at least 0.8. Session statistic d = mean near-duplicate flag over pairs 7 to 9 minus mean over pairs 1 to 3. Code: scripts/run_extension.py, scripts/analysis.py, scripts/common.py.

## Control

Within-session order shuffle: the same session's 10 queries in a random order (numpy default_rng, seed 20261201, one permutation per session in session order), with d computed the same way. This keeps each session's query set and overall repetition level and removes only order, so it is the strongest control available from the released fields. A real within-session order effect shows as d away from zero with the shuffled d near zero.

## Primary endpoint

Mean of d over evaluation sessions, with a 95% percentile bootstrap interval. Numerical target for "supported": interval entirely above 0 and outside the tie margin, with the shuffled control interval containing 0.

## Analysis plan

- Independent unit: the session. The bootstrap resamples sessions (2,000 replicates, seed 20261201; control seed 20261202), which clusters the 9 pairs of a session together.
- Precision floor: interval half width at most 0.5 pp. Dev slice standard deviation of d is 0.3953, so n = (1.96 x 0.3953 / 0.005)^2 = 24,007 sessions. At about 24,700 sessions the expected half width is 0.49 pp.
- Minimum detectable effect: (1.96 + 0.84) x 0.3953 / sqrt(24,700) = 0.70 pp at 80% power, two-sided alpha 0.05.
- Discordant floor: at least 200 sessions with d not equal to 0, or the verdict is inconclusive. Dev slice: 331 of 633 sessions were discordant.
- Equivalence margin for a tie: 1.0 pp. Tie when the whole interval lies inside (-1.0 pp, +1.0 pp).
- Verdicts (scripts/analysis.py classify): tie as above; supported when the lower bound is above 0 and not a tie; opposite when the upper bound is below 0 and not a tie; inconclusive otherwise.
- Discriminating power: the margin (1.0 pp) is about twice the expected half width (0.49 pp), so a tie and a nonzero effect can be told apart. The dev slice estimate (-4.845 pp) is about ten half widths from zero.

## Secondary measures

- Mechanism check: share of near-duplicate pairs that are exact string repeats, early (pairs 1 to 3) versus late (pairs 7 to 9). The retry mechanism predicts a higher late share. Reported as two proportions with their pair counts; no test.
- Shuffled-control mean and interval.
- Early and late near-duplicate pair counts.
- Context only, not part of the endpoint: the dev slice pooled near-duplicate rate by step for all multi-turn sessions was 24.99% at step 1 (20,813 pairs), 29.11% at step 4 (8,493) and 25.45% at step 9 (2,633), which does not rise monotonically.

## Costs

CPU only. The baseline loader took 86.2 s for the full file. Expected runner time is a few minutes for load plus Jaccard over about 24,700 x 18 pairs. Run through `prt heavy`. No paid service.

## Rerun tolerance

Deterministic given the data hash and seeds: a rerun must reproduce mean d exactly and the interval bounds to 1e-9. Any difference is a defect, not noise.

## Failure handling

- Hash mismatch or broken seal: the runner stops; nothing is written.
- Runner error: keep the run directory and log, write AMENDMENT-1.md with the cause and the fix, reseal, and run into a new directory name.
- Fewer than 200 discordant sessions or fewer than 24,007 sessions: report as registered and label the result as below the precision floor.
- The results directory already exists: the runner refuses to overwrite.

## Validation scope

The result applies to the released, cleaned logs at the pinned commit and to sessions of length 10 under one lexical similarity measure. It does not test the paper's LLM trajectory labels, other lengths, or semantic repetition that does not share words. Session boundaries come from the authors' sessionizer, which is not released.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py extension-main`
- Other session lengths and a semantic-similarity variant: not planned at quick depth.
