"""Discriminating-power check on the development slice (bucket 0) before the seal."""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import common  # noqa: E402

HALF_WIDTH_PP = 0.5


def main(out_rel="results/power-check.json"):
    out_path = os.path.join(common.PKG, out_rel)
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_rel}")
    df = common.add_bucket(common.load())
    per_bucket_L = df[df["session_len"] == analysis.L].groupby("bucket")["session_id"].nunique()
    dev = df[(df["bucket"] == common.DEV_BUCKET) & (df["session_len"] == analysis.L)]
    dev = dev.sort_values(["session_id", "query_id"])
    diffs, discordant = [], 0
    for _, g in dev.groupby("session_id", sort=False):
        q = g["query"].tolist()
        if len(q) != analysis.L:
            continue
        near, _ = analysis.pair_stats(q, common.jaccard)
        d = analysis.late_minus_early(near)
        diffs.append(d)
        discordant += d != 0
    diffs = np.array(diffs)
    sd = float(diffs.std(ddof=1))
    n_needed = math.ceil((1.96 * sd / (HALF_WIDTH_PP / 100)) ** 2)
    mean_per_bucket = float(per_bucket_L.mean())
    res = {
        "L": analysis.L, "dev_sessions_L": int(len(diffs)), "dev_discordant_sessions": int(discordant),
        "dev_mean_diff_pp": round(100 * float(diffs.mean()), 3), "dev_sd_diff": round(sd, 4),
        "half_width_pp_target": HALF_WIDTH_PP, "sessions_needed": n_needed,
        "sessions_L_per_bucket_mean": round(mean_per_bucket, 1),
        "sessions_L_all_buckets": int(per_bucket_L.sum()),
        "buckets_needed": math.ceil(n_needed / mean_per_bucket),
        "pooled_dev_near_dup_pp_by_step": None,
    }
    pooled = df[(df["bucket"] == common.DEV_BUCKET) & (df["session_len"] >= 2)].sort_values(["session_id", "query_id"])
    steps = {}
    for _, g in pooled.groupby("session_id", sort=False):
        near, _ = analysis.pair_stats(g["query"].tolist(), common.jaccard)
        for i, v in enumerate(near[:9]):
            steps.setdefault(i + 1, []).append(v)
    res["pooled_dev_near_dup_pp_by_step"] = {k: round(100 * float(np.mean(v)), 2) for k, v in sorted(steps.items())}
    res["pooled_dev_pairs_by_step"] = {k: len(v) for k, v in sorted(steps.items())}
    with open(out_path, "x") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
