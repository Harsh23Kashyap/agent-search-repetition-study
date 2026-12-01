"""Reimplements the Section 3 and Section 5 aggregates of arXiv 2601.17617v3 on the released TSV.

Session, interval and K statistics use the development slice only; totals and the
query frequency spectrum use every row (counts only). Writes results/baseline.json once.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402


def pct(num, den):
    return round(100.0 * num / den, 4) if den else None


def main(out_rel="results/baseline.json"):
    out_path = os.path.join(common.PKG, out_rel)
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_rel}")
    started = time.time()
    df = common.load()
    res = {"rows": int(len(df)), "sessions": int(df["session_id"].nunique())}

    counts = df["query"].value_counts()
    res["distinct_queries"] = int(len(counts))
    res["singleton_distinct_pct"] = pct((counts == 1).sum(), len(counts))
    res["at_most_3_distinct_pct"] = pct((counts <= 3).sum(), len(counts))
    res["top10_request_pct"] = pct(counts.iloc[:10].sum(), len(df))
    res["top100_request_pct"] = pct(counts.iloc[:100].sum(), len(df))
    del counts

    df = common.add_bucket(df.drop(columns=["query"]))
    dev = df[df["bucket"] == common.DEV_BUCKET].sort_values(["session_id", "query_id"])
    del df
    sess = dev.groupby("session_id").agg(n=("query_id", "size"), session_len=("session_len", "first"),
                                         k_min=("retrieval_depth", "min"), k_max=("retrieval_depth", "max"),
                                         k_odd=("retrieval_depth", lambda k: (~k.isin([1, 5, 10])).any()))
    res["dev_sessions"] = int(len(sess))
    res["dev_rows"] = int(len(dev))
    res["dev_session_len_matches_rows_pct"] = pct((sess["n"] == sess["session_len"]).sum(), len(sess))
    res["dev_single_query_pct"] = pct((sess["n"] == 1).sum(), len(sess))
    multi = sess[sess["n"] >= 2]
    res["dev_multi_sessions"] = int(len(multi))
    res["dev_multi_len_le10_sessions_pct"] = pct((multi["n"] <= 10).sum(), len(multi))
    res["dev_multi_len_le10_requests_pct"] = pct(multi.loc[multi["n"] <= 10, "n"].sum(), multi["n"].sum())

    gaps = dev.groupby("session_id")["time_offset"].diff().dropna()
    res["dev_intervals"] = int(len(gaps))
    res["dev_negative_intervals"] = int((gaps < 0).sum())
    res["dev_interval_0_10s_pct"] = pct(((gaps >= 0) & (gaps <= 10)).sum(), len(gaps))
    res["dev_interval_lt60s_pct"] = pct((gaps < 60).sum(), len(gaps))

    res["dev_sessions_k_outside_1_5_10_pct"] = pct(sess["k_odd"].sum(), len(sess))
    res["dev_requests_k_in_1_5_10_pct"] = pct(dev["retrieval_depth"].isin([1, 5, 10]).sum(), len(dev))
    res["dev_sessions_vary_k_pct"] = pct((sess["k_min"] != sess["k_max"]).sum(), len(sess))
    res["seconds"] = round(time.time() - started, 1)

    with common_open(out_path) as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    print(json.dumps(res, indent=1))


def common_open(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return open(path, "x")


if __name__ == "__main__":
    main(*sys.argv[1:])
