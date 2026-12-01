"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    summary = json.load(open(os.path.join(PKG, "results", "extension-main", "summary.json")))
    for key, src in (("primary", summary["primary_late_minus_early"]), ("control", summary["control_shuffled"])):
        got = data["chart"][key]
        want = (src["mean"] * 100, src["ci95"][0] * 100, src["ci95"][1] * 100)
        for name, w in zip(("mean_pp", "lo_pp", "hi_pp"), want):
            if abs(got[name] - w) > 0.005:
                problems.append(f"chart {key} {name} {got[name]} differs from summary {w:.4f}")
    claim_text = {c["id"]: c["text"] for c in data["claims"]}
    for key, value in (("primary", "-3.20"), ("control", "-0.18")):
        if f"{data['chart'][key]['mean_pp']:.2f}" != value or value not in claim_text[data["chart"][key]["claim"]]:
            problems.append(f"chart {key} mean does not match its claim")
    ex = json.load(open(os.path.join(PKG, "results", "site-examples.json")))
    if ex["examples"] != data["examples"] or ex["source"] != data["examples_source"]:
        problems.append("examples differ from results/site-examples.json")
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
    from check_export import recompute
    for e in data["examples"]:
        if recompute(e["queries"]) != (e["early_near"], e["late_near"], [p["near"] for p in e["pairs"]]):
            problems.append(f"example {e['session_id']} flags do not recompute")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
