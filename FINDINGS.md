# Findings: does query repetition build up inside agent search sessions?

Source paper: Agentic Search in the Wild (arXiv 2601.17617v3, SIGIR 2026). Data: the released DeepResearchGym agent search logs, Hugging Face `cx-cmu/deepresearchgym-agentic-search-logs`, commit 185a4bfff3532b9f98b2578ba4534f50a37ae17f, CC BY 4.0.

## Primary result

In 24,512 sessions of length 10 (hash buckets 1 to 38 of 100), near-duplicate adjacent queries (word-set Jaccard at least 0.8) were less common late in a session than early. Over pairs 1 to 3, 28,587 of 73,536 pairs were near-duplicates (38.87%). Over pairs 7 to 9, 26,234 of 73,536 were (35.67%). The mean per-session difference, late minus early, is -3.20 pp, with a 95% session bootstrap interval of -3.70 to -2.68 pp. 13,104 of 24,512 sessions (53.46%) had a nonzero difference.

The registered hypothesis predicted a positive difference: late repetition above early repetition. It is not supported. The registered verdict rule returns "opposite".

## Control

When each session's 10 queries are shuffled into a random order, the mean difference is -0.18 pp, interval -0.60 to +0.21 pp. That interval contains 0, as the protocol requires before an order effect can be read. So the observed difference depends on the order of the queries, not only on which queries a session holds.

## What failed

- Precision floor: the registered maximum interval half width was 0.5 pp. The observed half width is 0.510 pp, just over the floor. The standard for this work treats a result below its precision floor as inconclusive, so the headline is inconclusive on precision. The registered verdict rule still returns "opposite", and the whole interval lies more than 5 half widths below zero.
- Mechanism check: the retry mechanism predicted a higher exact-repeat share late. Among near-duplicate pairs the exact-repeat share was 75.37% early (28,587 pairs) and 73.06% late (26,234 pairs). It is lower late, against the mechanism. No test was registered for this.
- Before the seal, the development slice (bucket 0, 633 length-10 sessions, excluded from the cohort) already showed -4.845 pp. The hypothesis was registered as first written and was not changed after that.

## How this relates to the paper

The paper reports that the share of LLM-labelled Repetition steps rises with step index (42.68% by step 9 for Declarative sessions). That curve pools sessions of different lengths and uses gpt-5-nano labels on a sample. This study holds length fixed at 10, uses one lexical measure on the released, cleaned logs, and uses no labels. The two results answer different questions. A falling within-session lexical rate and a rising pooled label share can both hold if long sessions repeat more overall. This study does not test that explanation.

## Checks

- Baseline: the released file has 14,343,494 requests and 3,988,662 sessions, within 1% of the paper's 14.44M and 3.97M. 47.79% of sessions hold one query, against 47.77% in the paper. Two pacing shares and the share of sessions that vary K fall outside tolerance: 60.64% vs 56.12%, 90.28% vs 89.21%, 0.67% vs 1.35%. These are recorded as release drift.
- A separately written validator recomputed every reported value from the raw file and passed 24 of 24 checks. It rejected 7 of 7 deliberately corrupted results.
- A clean rerun into a new directory matched the first run on 14 of 14 compared fields, with 0 differences.

## Limits

- One session length (10), one similarity measure (word-set Jaccard, threshold 0.8) and one release of the logs.
- Session boundaries come from the authors' sessionizer, which is not released.
- Semantic repetition without shared words is not measured.
- The paper's LLM trajectory labels are not released and were not reproduced.

## Unrun

- The validator on the rerun output: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python -B ./validate/validate_extension.py extension-rerun`
- The baseline unit check: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/baseline_units.py`
- Other session lengths, a semantic-similarity variant and the held-out buckets 39 to 99: not planned at quick depth.
