"""Write results/site-examples.json: real length-10 cohort sessions from the released TSV, read in file order.

Picks the first two sessions in each of three groups (fewer near-duplicates late, more late, equal but nonzero),
using the same cohort rule and Jaccard measure as PROTOCOL.md, reimplemented here with the standard library.
"""
import csv
import hashlib
import json
import os
import re
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA = os.path.join(PKG, "private", "data", "agentic_search_sessions.tsv")
OUT = os.path.join(PKG, "results", "site-examples.json")
TOKEN = re.compile(r"\w+", re.UNICODE)
PER_GROUP = 2


def bucket(session_id):
    return int(hashlib.sha256(session_id.encode("utf-8")).hexdigest()[:8], 16) % 100


def jaccard(a, b):
    ta, tb = set(TOKEN.findall(a.lower())), set(TOKEN.findall(b.lower()))
    if not ta and not tb:
        return 1.0
    return len(ta & tb) / len(ta | tb)


def describe(sid, rows):
    rows.sort(key=lambda r: int(r["query_id"]))
    queries = [r["query"] for r in rows]
    pairs = []
    for i in range(9):
        j = jaccard(queries[i], queries[i + 1])
        pairs.append({"pair": i + 1, "jaccard": round(j, 4), "near": j >= 0.8, "exact": queries[i] == queries[i + 1]})
    early = sum(p["near"] for p in pairs[:3])
    late = sum(p["near"] for p in pairs[6:])
    return {"session_id": sid, "queries": queries, "seconds": [int(r["time_offset"]) for r in rows],
            "pairs": pairs, "early_near": early, "late_near": late, "d_pp": round((late - early) / 3 * 100, 2)}


def group_of(ex):
    if ex["late_near"] < ex["early_near"]:
        return "fewer late"
    if ex["late_near"] > ex["early_near"]:
        return "more late"
    return "equal" if ex["early_near"] > 0 else None


def main():
    picked = {"fewer late": [], "more late": [], "equal": []}
    seen = set()
    current, rows = None, []
    with open(DATA, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        for row in reader:
            sid = row["session_id"]
            if sid != current:
                if current is not None and len(rows) == 10:
                    ex = describe(current, rows)
                    g = group_of(ex)
                    if g and len(picked[g]) < PER_GROUP:
                        picked[g].append(ex)
                if sid in seen:
                    sys.exit(f"rows of session {sid} are not contiguous")
                seen.add(sid)
                current, rows = sid, []
                if all(len(v) == PER_GROUP for v in picked.values()):
                    break
            if row["session_len"] == "10" and 1 <= bucket(sid) <= 38:
                rows.append(row)
    examples = [dict(ex, group=g) for g, exs in picked.items() for ex in exs]
    out = {"source": "cx-cmu/deepresearchgym-agentic-search-logs@185a4bfff3532b9f98b2578ba4534f50a37ae17f (CC BY 4.0)",
           "rule": "first sessions in file order with session_len 10, exactly 10 rows, hash bucket 1 to 38",
           "examples": examples}
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print("wrote", os.path.relpath(OUT, PKG), len(examples), "examples")


if __name__ == "__main__":
    main()
