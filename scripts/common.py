"""Shared loading, slicing and similarity code for the baseline and the extension."""
import csv
import hashlib
import os
import re

import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "private", "data", "agentic_search_sessions.tsv")
DATA_SHA256 = "38b5613f4241d19edefc7fb131a4f374fe4d976604ead6189986ab38a430002a"
DEV_BUCKET = 0
N_BUCKETS = 100

COLUMNS = ["session_id", "session_len", "query_id", "query", "time_offset", "retrieval_depth"]
DTYPES = {"session_id": "string", "session_len": "int32", "query_id": "int32", "query": "string",
          "time_offset": "int64", "retrieval_depth": "int32"}


def bucket(session_id):
    return int(hashlib.sha256(session_id.encode("utf-8")).hexdigest()[:8], 16) % N_BUCKETS


def load(path=DATA, columns=None):
    # QUOTE_MINIMAL: 15,475 of 14,358,970 physical lines belong to quoted queries that span lines.
    return pd.read_csv(path, sep="\t", quoting=csv.QUOTE_MINIMAL, dtype=DTYPES, usecols=columns,
                       keep_default_na=False, na_values=[], engine="c")


def add_bucket(df):
    ids = df["session_id"].drop_duplicates()
    mapping = pd.Series([bucket(s) for s in ids], index=ids.values)
    return df.assign(bucket=df["session_id"].map(mapping).astype("int16"))


TOKEN = re.compile(r"\w+", re.UNICODE)


def tokens(text):
    return set(TOKEN.findall(text.lower()))


def jaccard(a, b):
    ta, tb = tokens(a), tokens(b)
    if not ta and not tb:
        return 1.0
    return len(ta & tb) / len(ta | tb)
