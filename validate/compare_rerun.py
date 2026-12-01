"""Compare a clean rerun summary with the first run by the PROTOCOL.md Rerun tolerance rule.

Mean d and every count must match exactly; interval bounds to 1e-9. Timings are excluded.
Usage: python compare_rerun.py <first_run> <rerun> <command used for the rerun>
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDED = {"seconds"}
CI_TOL = 1e-9


def flatten(d, prefix=""):
    out = {}
    for k, v in d.items():
        p = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            out.update(flatten(v, p))
        elif isinstance(v, list):
            out.update({f"{p}[{i}]": x for i, x in enumerate(v)})
        else:
            out[p] = v
    return out


def main(first, rerun, command):
    a = flatten(json.load(open(os.path.join(PKG, "results", first, "summary.json"))))
    b = flatten(json.load(open(os.path.join(PKG, "results", rerun, "summary.json"))))
    keys = sorted((set(a) | set(b)) - EXCLUDED)
    diffs, tol = [], {}
    for k in keys:
        t = CI_TOL if ".ci95[" in k else 0.0
        tol[k] = t
        x, y = a.get(k), b.get(k)
        same = x == y if t == 0.0 or not isinstance(x, float) or not isinstance(y, float) else abs(x - y) <= t
        if not same:
            diffs.append({"field": k, "first": x, "rerun": y})
    rec = {
        "label": "clean rerun",
        "environment": "same locked venv (environment/.venv from environment/uv.lock, not rebuilt); "
                       "PYTHONDONTWRITEBYTECODE=1, python -B, PYTHONNOUSERSITE=1, PIP_NO_CACHE_DIR=1; new run directory",
        "commands": [command],
        "first_run": f"results/{first}/summary.json",
        "rerun": f"results/{rerun}/summary.json",
        "compared": keys,
        "excluded_fields": sorted(EXCLUDED),
        "tolerances": {k: v for k, v in tol.items() if v} | {"all other fields": "exact"},
        "matched": not diffs,
        "differences": diffs,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
        f.write("\n")
    print(json.dumps({"matched": rec["matched"], "fields": len(keys), "differences": diffs}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
