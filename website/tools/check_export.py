"""Check a case note exported from the site. Usage: python3 website/tools/check_export.py <file.json>

Accepts the file only if its provenance matches the built data.json and claims.json, and if the near-duplicate
flags and early/late counts recompute from the exported query text under the PROTOCOL.md rule.
"""
import json
import os
import re
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)
TOKEN = re.compile(r"\w+", re.UNICODE)


def jaccard(a, b):
    ta, tb = set(TOKEN.findall(a.lower())), set(TOKEN.findall(b.lower()))
    if not ta and not tb:
        return 1.0
    return len(ta & tb) / len(ta | tb)


def recompute(queries):
    flags = [jaccard(queries[i], queries[i + 1]) >= 0.8 for i in range(9)]
    return sum(flags[:3]), sum(flags[6:]), flags


def check(path):
    problems = []
    note = json.load(open(path))
    data_path = os.path.join(SITE, "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(SITE, "public", "data.json")
    data = json.load(open(data_path))
    claims = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if note.get("schema") != 1:
        problems.append("schema is not 1")
    if note.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the built data.json")
    if note.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = note.get("claim_ids") or []
    if not ids or not set(ids) <= claims:
        problems.append(f"claim ids not all in claims.json: {ids}")
    case = note.get("case", {})
    known = {e["session_id"]: e for e in data["examples"]}
    src = known.get(case.get("session_id"))
    if src is None:
        problems.append("session_id is not one of the bundled cases")
    else:
        if case.get("queries") != src["queries"]:
            problems.append("query text differs from the released session")
        queries = case.get("queries") or []
        if len(queries) != 10:
            problems.append("a case needs exactly 10 queries")
        else:
            early, late, flags = recompute(queries)
            if [p.get("near") for p in case.get("pairs", [])] != flags:
                problems.append("pair flags do not recompute from the query text")
            if (case.get("early_near"), case.get("late_near")) != (early, late):
                problems.append("early or late counts do not recompute")
            if abs(case.get("d_pp", 999) - round((late - early) / 3 * 100, 2)) > 0.005:
                problems.append("d_pp does not recompute")
    cmp = note.get("cohort", {})
    if cmp.get("mean_pp") != data["chart"]["primary"]["mean_pp"]:
        problems.append("cohort mean differs from data.json")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(check(sys.argv[1]))
