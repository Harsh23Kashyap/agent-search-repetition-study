"""Sealed runner for the composition-controlled repetition test (PROTOCOL.md).

Refuses to start if the seal is broken or the data hash differs, and refuses to
overwrite an existing run directory.
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import common  # noqa: E402

TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(common.PKG)), "toolkit")
sys.path.insert(0, TOOLKIT)
from prt import integrity  # noqa: E402

EVAL_BUCKETS = tuple(range(1, 39))
SEED = 20261201
REPS = 2000
MARGIN = 0.01
MIN_DISCORDANT = 200


def preflight(pkg, data_path):
    problems = integrity.check_seal(pkg) if os.path.exists(os.path.join(pkg, "results/freeze.json")) else ["no seal"]
    if problems:
        return problems
    if integrity.sha256_file(data_path) != common.DATA_SHA256:
        return ["data sha256 differs from the registered value"]
    return []


def session_table(df, rng):
    rows = []
    for sid, g in df.groupby("session_id", sort=False):
        q = g["query"].tolist()
        if len(q) != analysis.L:
            continue
        near, exact = analysis.pair_stats(q, common.jaccard)
        shuffled = list(q)
        rng.shuffle(shuffled)
        near_s, _ = analysis.pair_stats(shuffled, common.jaccard)
        rows.append({
            "d": analysis.late_minus_early(near), "d_shuffled": analysis.late_minus_early(near_s),
            "early_near": int(near[analysis.EARLY].sum()), "late_near": int(near[analysis.LATE].sum()),
            "early_exact": int((exact & near)[analysis.EARLY].sum()),
            "late_exact": int((exact & near)[analysis.LATE].sum()),
        })
    return rows


def summarise(rows):
    d = np.array([r["d"] for r in rows])
    ds = np.array([r["d_shuffled"] for r in rows])
    mean, lo, hi = analysis.bootstrap_ci(d, SEED, REPS)
    smean, slo, shi = analysis.bootstrap_ci(ds, SEED + 1, REPS)
    discordant = int((d != 0).sum())
    early_near = sum(r["early_near"] for r in rows)
    late_near = sum(r["late_near"] for r in rows)
    verdict = analysis.classify(lo, hi, MARGIN)
    if discordant < MIN_DISCORDANT:
        verdict = "inconclusive"
    return {
        "sessions": len(rows), "discordant_sessions": discordant,
        "primary_late_minus_early": {"mean": mean, "ci95": [lo, hi]},
        "control_shuffled": {"mean": smean, "ci95": [slo, shi]},
        "verdict": verdict, "margin": MARGIN,
        "mechanism_exact_share": {
            "early": sum(r["early_exact"] for r in rows) / early_near if early_near else None,
            "late": sum(r["late_exact"] for r in rows) / late_near if late_near else None,
            "early_near_pairs": early_near, "late_near_pairs": late_near,
        },
    }


def main(run_name="extension-main"):
    pkg = common.PKG
    out_dir = os.path.join(pkg, "results", run_name)
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite results/{run_name}")
    problems = preflight(pkg, common.DATA)
    if problems:
        sys.exit("preflight failed: " + "; ".join(problems))
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    started = time.time()
    integrity.append_progress(progress, {"event": "start", "t": started})
    df = common.add_bucket(common.load())
    df = df[df["bucket"].isin(EVAL_BUCKETS) & (df["session_len"] == analysis.L)]
    df = df.sort_values(["session_id", "query_id"])
    integrity.append_progress(progress, {"event": "loaded", "rows": int(len(df)), "t": time.time()})
    rows = session_table(df, np.random.default_rng(SEED))
    res = summarise(rows)
    res["seconds"] = round(time.time() - started, 1)
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    integrity.append_progress(progress, {"event": "done", "t": time.time()})
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
