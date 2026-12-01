"""Spectrum shares per request as well as per distinct query, to settle the unit of Section 3.

Counts exact query strings over every row. Writes results/baseline-units.json once.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402


def main(out_rel="results/baseline-units.json"):
    out_path = os.path.join(common.PKG, out_rel)
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_rel}")
    counts = common.load(columns=["query"])["query"].value_counts()
    rows = int(counts.sum())
    res = {"rows": rows, "distinct_queries": int(len(counts))}
    for k in (1, 2, 3):
        res[f"distinct_with_count_{k}"] = int((counts == k).sum())
    res["requests_from_singletons_pct"] = round(100.0 * counts[counts == 1].sum() / rows, 4)
    res["requests_from_count_le3_pct"] = round(100.0 * counts[counts <= 3].sum() / rows, 4)
    with open(out_path, "x") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
