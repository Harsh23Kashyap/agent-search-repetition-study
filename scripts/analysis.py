"""Per-session statistics for the composition-controlled repetition test."""
import numpy as np

NEAR_DUP = 0.8
L = 10
EARLY = slice(0, 3)
LATE = slice(L - 4, L - 1)


def pair_stats(queries, jaccard):
    """Near-duplicate and exact-repeat flags for each adjacent pair of one ordered session."""
    j = np.array([jaccard(a, b) for a, b in zip(queries[:-1], queries[1:])])
    exact = np.array([a == b for a, b in zip(queries[:-1], queries[1:])])
    return j >= NEAR_DUP, exact


def late_minus_early(near):
    return float(near[LATE].mean() - near[EARLY].mean())


def bootstrap_ci(values, seed, reps=2000):
    values = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(values), size=(reps, len(values)))
    means = values[idx].mean(axis=1)
    return float(values.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def classify(lo, hi, margin):
    if -margin < lo and hi < margin:
        return "tie"
    if lo > 0:
        return "supported"
    if hi < 0:
        return "opposite"
    return "inconclusive"
