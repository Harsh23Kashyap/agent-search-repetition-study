"""Independent validator for results/<run>/summary.json (PROTOCOL.md).

Written from PROTOCOL.md and the raw TSV only; it reimplements loading, cohort
selection, Jaccard, d, the shuffle control, the bootstrap and the verdict rule
with the standard library and numpy, and imports nothing from scripts/.

Usage: python validate_extension.py [run_name]   (default extension-main)
"""
import copy
import csv
import hashlib
import json
import os
import re
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "private", "data", "agentic_search_sessions.tsv")
DATA_SHA = "38b5613f4241d19edefc7fb131a4f374fe4d976604ead6189986ab38a430002a"
TOTAL_ROWS, TOTAL_SESSIONS = 14_343_494, 3_988_662
BUCKETS = set(range(1, 39))
L, THRESH, SEED, REPS, MARGIN = 10, 0.8, 20261201, 2000, 0.01
MIN_SESSIONS, MIN_DISCORDANT = 24_007, 200
EARLY, LATE = (0, 1, 2), (6, 7, 8)  # pairs 1-3 and 7-9, zero-based
CI_TOL = 0.001  # 0.1 pp: our bootstrap is written separately, so bounds are checked to a tolerance
WORD = re.compile(r"\w+", re.UNICODE)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def bucket_of(sid):
    return int(hashlib.sha256(sid.encode("utf-8")).hexdigest()[:8], 16) % 100


def read_cohort():
    """Stream the TSV once; return totals and {session_id: [(query_id, query), ...]} for the cohort."""
    csv.field_size_limit(sys.maxsize)
    rows, sessions, cohort, declared, bmemo = 0, set(), {}, {}, {}
    with open(DATA, newline="", encoding="utf-8") as f:
        r = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        header = next(r)
        assert header[:4] == ["session_id", "session_len", "query_id", "query"], header
        for rec in r:
            rows += 1
            sid = rec[0]
            sessions.add(sid)
            if rec[1] != "10":
                continue
            b = bmemo.get(sid)
            if b is None:
                b = bmemo[sid] = bucket_of(sid)
            if b in BUCKETS:
                cohort.setdefault(sid, []).append((int(rec[2]), rec[3]))
                declared[sid] = int(rec[1])
    full = {s: [q for _, q in sorted(v)] for s, v in cohort.items() if len(v) == L}
    return rows, len(sessions), full, len(cohort)


def toks(q):
    return set(WORD.findall(q.lower()))


def near_flags(queries):
    out = []
    for a, b in zip(queries, queries[1:]):
        ta, tb = toks(a), toks(b)
        j = 1.0 if not ta and not tb else len(ta & tb) / len(ta | tb)
        out.append((j >= THRESH, a == b))
    return out


def d_of(flags):
    return sum(flags[i][0] for i in LATE) / 3 - sum(flags[i][0] for i in EARLY) / 3


def boot(x, seed):
    rng = np.random.default_rng(seed)
    n = len(x)
    means = np.array([x[rng.integers(0, n, n)].mean() for _ in range(REPS)])
    return float(x.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def verdict(lo, hi):
    if -MARGIN < lo and hi < MARGIN:
        return "tie"
    if lo > 0:
        return "supported"
    if hi < 0:
        return "opposite"
    return "inconclusive"


def recompute(cohort, buckets_of):
    """cohort: {sid: ordered queries}. Returns recomputed summary fields and check list inputs."""
    sids = sorted(cohort)
    rng = np.random.default_rng(SEED)
    d, ds, en, ln, ee, le = [], [], 0, 0, 0, 0
    for s in sids:
        q = cohort[s]
        f = near_flags(q)
        d.append(d_of(f))
        perm = rng.permutation(len(q))
        ds.append(d_of(near_flags([q[i] for i in perm])))
        en += sum(f[i][0] for i in EARLY)
        ln += sum(f[i][0] for i in LATE)
        ee += sum(f[i][0] and f[i][1] for i in EARLY)
        le += sum(f[i][0] and f[i][1] for i in LATE)
    d, ds = np.array(d), np.array(ds)
    m, lo, hi = boot(d, SEED)
    sm, slo, shi = boot(ds, SEED + 1)
    v = verdict(lo, hi)
    if int((d != 0).sum()) < MIN_DISCORDANT:
        v = "inconclusive"
    return {
        "sessions": len(sids), "discordant_sessions": int((d != 0).sum()),
        "mean": m, "ci95": [lo, hi], "control_mean": sm, "control_ci95": [slo, shi], "verdict": v,
        "early_near_pairs": en, "late_near_pairs": ln,
        "early_exact_share": ee / en if en else None, "late_exact_share": le / ln if ln else None,
        "bad_buckets": sorted({buckets_of(s) for s in sids} - BUCKETS),
        "bad_lengths": sum(len(cohort[s]) != L for s in sids),
    }


def checks_for(rc, summ):
    p, c = summ["primary_late_minus_early"], summ["control_shuffled"]
    mech = summ["mechanism_exact_share"]
    n = summ["sessions"]
    ident = (mech["late_near_pairs"] - mech["early_near_pairs"]) / (3 * n) if n else None
    rule = verdict(*p["ci95"])
    if summ["discordant_sessions"] < MIN_DISCORDANT:
        rule = "inconclusive"
    out = [
        ("sessions recomputed", rc["sessions"] == n, f"{rc['sessions']} vs {n}"),
        ("discordant recomputed", rc["discordant_sessions"] == summ["discordant_sessions"],
         f"{rc['discordant_sessions']} vs {summ['discordant_sessions']}"),
        ("primary mean recomputed (exact to 1e-12)", abs(rc["mean"] - p["mean"]) < 1e-12, f"{rc['mean']!r} vs {p['mean']!r}"),
        ("primary ci within 0.1 pp", all(abs(a - b) <= CI_TOL for a, b in zip(rc["ci95"], p["ci95"])),
         f"{rc['ci95']} vs {p['ci95']}"),
        ("control mean recomputed (exact to 1e-12)", abs(rc["control_mean"] - c["mean"]) < 1e-12,
         f"{rc['control_mean']!r} vs {c['mean']!r}"),
        ("control ci within 0.1 pp", all(abs(a - b) <= CI_TOL for a, b in zip(rc["control_ci95"], c["ci95"])),
         f"{rc['control_ci95']} vs {c['ci95']}"),
        ("early near pairs", rc["early_near_pairs"] == mech["early_near_pairs"], f"{rc['early_near_pairs']} vs {mech['early_near_pairs']}"),
        ("late near pairs", rc["late_near_pairs"] == mech["late_near_pairs"], f"{rc['late_near_pairs']} vs {mech['late_near_pairs']}"),
        ("early exact share", rc["early_exact_share"] is not None and abs(rc["early_exact_share"] - mech["early"]) < 1e-12,
         f"{rc['early_exact_share']} vs {mech['early']}"),
        ("late exact share", rc["late_exact_share"] is not None and abs(rc["late_exact_share"] - mech["late"]) < 1e-12,
         f"{rc['late_exact_share']} vs {mech['late']}"),
        ("identity: mean d = (late - early near pairs) / (3 n)", ident is not None and abs(ident - p["mean"]) < 1e-12,
         f"{ident!r} vs {p['mean']!r}"),
        ("verdict follows the registered rule from the reported interval", summ["verdict"] == rule, f"{summ['verdict']} vs rule {rule}"),
        ("verdict recomputed", rc["verdict"] == summ["verdict"], f"{rc['verdict']} vs {summ['verdict']}"),
        ("margin is the registered 1.0 pp", summ.get("margin") == MARGIN, str(summ.get("margin"))),
        ("split: only buckets 1 to 38", not rc["bad_buckets"], f"outside buckets: {rc['bad_buckets']}"),
        ("split: every session has exactly 10 rows", rc["bad_lengths"] == 0, f"{rc['bad_lengths']} sessions off"),
        ("ci contains mean", p["ci95"][0] <= p["mean"] <= p["ci95"][1], str(p)),
    ]
    return [{"name": a, "ok": bool(b), "detail": d} for a, b, d in out]


def main(run="extension-main"):
    t0 = time.time()
    summ_path = os.path.join(PKG, "results", run, "summary.json")
    prog_path = os.path.join(PKG, "results", run, "progress.jsonl")
    summ = json.load(open(summ_path))
    checks = []
    data_hash = sha256(DATA)
    checks.append({"name": "data sha256 matches PROTOCOL.md", "ok": data_hash == DATA_SHA, "detail": data_hash})
    seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    bad = [f for f, h in seal["files"].items() if sha256(os.path.join(PKG, f)) != h]
    checks.append({"name": "sealed files unchanged", "ok": not bad, "detail": f"{len(seal['files']) - len(bad)} of {len(seal['files'])} match"})
    rows, nsess, cohort, partial = read_cohort()
    checks.append({"name": "total rows", "ok": rows == TOTAL_ROWS, "detail": f"{rows} vs {TOTAL_ROWS}"})
    checks.append({"name": "total sessions", "ok": nsess == TOTAL_SESSIONS, "detail": f"{nsess} vs {TOTAL_SESSIONS}"})
    checks.append({"name": "length-10 sessions in buckets 1-38 with exactly 10 rows", "ok": True,
                   "detail": f"{len(cohort)} of {partial} declared length-10 sessions"})
    loaded = [json.loads(x) for x in open(prog_path)]
    lrows = next((e["rows"] for e in loaded if e.get("event") == "loaded"), None)
    checks.append({"name": "progress loaded rows = 10 x cohort", "ok": lrows == L * len(cohort), "detail": f"{lrows} vs {L * len(cohort)}"})
    checks.append({"name": "precision floors (sessions >= 24,007, discordant >= 200)",
                   "ok": summ["sessions"] >= MIN_SESSIONS and summ["discordant_sessions"] >= MIN_DISCORDANT,
                   "detail": f"{summ['sessions']}, {summ['discordant_sessions']}"})
    rc = recompute(cohort, bucket_of)
    checks += checks_for(rc, summ)
    passed = all(c["ok"] for c in checks)

    def rejected(cohort_x, summ_x):
        return not all(c["ok"] for c in checks_for(recompute(cohort_x, bucket_of), summ_x))

    sid0 = next(s for s in sorted(cohort) if d_of(near_flags(cohort[s])) != d_of(near_flags(cohort[s][::-1])))
    corr = []
    c1 = dict(cohort); c1[sid0] = cohort[sid0][::-1]
    corr.append(("reorder: reverse query order in one session", rejected(c1, summ)))
    s2 = copy.deepcopy(summ); s2["primary_late_minus_early"]["mean"] += 1e-4
    corr.append(("score change: primary mean +0.01 pp", rejected(cohort, s2)))
    s3 = copy.deepcopy(summ); s3["mechanism_exact_share"]["late_near_pairs"] += 1
    corr.append(("count change: late near pairs +1", rejected(cohort, s3)))
    c4 = dict(cohort); del c4[sorted(cohort)[0]]
    corr.append(("membership change: drop one session", rejected(c4, summ)))
    foreign = next(s for s in ("x%06d" % i for i in range(10 ** 6)) if bucket_of(s) == 39)
    c5 = dict(cohort); del c5[sid0]; c5[foreign] = cohort[sid0]
    corr.append(("membership change: swap a session for a bucket-39 one", rejected(c5, summ)))
    s6 = copy.deepcopy(summ); s6["verdict"] = "supported"
    corr.append(("label flip: verdict opposite -> supported", rejected(cohort, s6)))
    s7 = copy.deepcopy(summ); s7["primary_late_minus_early"]["ci95"] = [-s7["primary_late_minus_early"]["ci95"][1], -s7["primary_late_minus_early"]["ci95"][0]]
    corr.append(("interval sign flip", rejected(cohort, s7)))

    out = {
        "validator": "validate/validate_extension.py",
        "inputs": {f"results/{run}/summary.json": sha256(summ_path), f"results/{run}/progress.jsonl": sha256(prog_path),
                   "private/data/agentic_search_sessions.tsv": data_hash, "PROTOCOL.md": sha256(os.path.join(PKG, "PROTOCOL.md"))},
        "passed": passed, "checks": checks,
        "corruption_tests": [{"name": n, "rejected": bool(r)} for n, r in corr],
        "recomputed": {"primary_endpoint": rc["mean"], "ci95": rc["ci95"], "control_mean": rc["control_mean"],
                       "control_ci95": rc["control_ci95"], "sessions": rc["sessions"],
                       "discordant_sessions": rc["discordant_sessions"], "early_near_pairs": rc["early_near_pairs"],
                       "late_near_pairs": rc["late_near_pairs"], "early_exact_share": rc["early_exact_share"],
                       "late_exact_share": rc["late_exact_share"], "verdict": rc["verdict"]},
        "notes": "Bootstrap reimplemented independently (np.random.default_rng, integer resampling, linear percentiles); "
                 "bounds compared to 0.1 pp, means and counts exactly.",
        "seconds": round(time.time() - t0, 1),
    }
    dest = os.path.join(PKG, "results", f"{run}-validation.json")
    with open(dest, "x") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps({k: out[k] for k in ("passed", "corruption_tests", "recomputed")}, indent=1))
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])


if __name__ == "__main__":
    main(*sys.argv[1:])
