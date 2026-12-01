# Ideas

## Candidates

1. Composition-controlled repetition curve. In sessions of one fixed length, compare the near-duplicate rate (Jaccard over lowercased word tokens at least 0.8) of late adjacent pairs with early pairs, against a within-session order shuffle. Separates within-session build-up from session-length composition. Uses only released fields.
2. Retrieval-depth change after repetition. Test whether an agent that issues a near-duplicate query also changes K more often than after a non-duplicate query, which would point to retry policies. Uses released K and query text; K varies in only 1.35% of sessions per the paper, so the event count may be too small.
3. Pacing by trajectory proxy. Compare within-session intervals after near-duplicate pairs versus other pairs; short intervals after repeats would suggest automatic retries rather than reasoning steps. The paper warns that latency mixes inference, batching and network delay, so the reading would stay weak.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the chosen paper itself: Section 7 reports the Repetition share by step from gpt-5-nano labels, and Table 4 reports Repetition pair Jaccard 81.63%. Candidate 1 differs by fixing session length and using a shuffle control, without LLM labels. No claim of novelty is made.

## Chosen hypothesis

Candidate 1. Mechanism: an agent that gets weak results tends to reissue the same query, and each failed retry makes another retry more likely, so near-duplicates should pile up later in a session even when session length is held fixed. Hypothesis: in sessions of a fixed length L, the per-session near-duplicate rate over the last three adjacent pairs exceeds the rate over the first three adjacent pairs.

Outcomes that can be told apart:
- Supported: the mean session-level late minus early difference is positive, its 95% cluster bootstrap interval excludes zero, and the same statistic under a within-session order shuffle is near zero.
- Opposite: the interval lies below zero (repeats cluster early, for example a first retry right after a failed opening query).
- Tie: the interval lies inside the equivalence margin fixed in PROTOCOL.md, which would mean the paper's rising step curve comes from which sessions are long.
- Inconclusive: the interval crosses zero and also leaves the margin.

Mechanism check: the share of near-duplicate pairs that are exact string repeats. If retries drive the effect, exact repeats should make up a larger share of late near-duplicates than of early ones.
