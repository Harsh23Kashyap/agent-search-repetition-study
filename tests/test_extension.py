import json
import os
import sys

import numpy as np
import pandas as pd
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import analysis  # noqa: E402
import common  # noqa: E402
import run_extension  # noqa: E402


def test_jaccard():
    assert common.jaccard("Compass Media Ltd", "compass media ltd.") == 1.0
    assert common.jaccard("a b", "c d") == 0.0
    assert common.jaccard("a b c", "a b d") == pytest.approx(0.5)


def test_bucket_is_stable_and_in_range():
    assert common.bucket("76e8732997df8c9e") == common.bucket("76e8732997df8c9e")
    assert 0 <= common.bucket("cd9affc0d442b4bf") < common.N_BUCKETS


def test_late_minus_early_counts_last_three_pairs():
    q = ["a", "b", "c", "d", "e", "f", "g", "g", "g", "g"]
    near, exact = analysis.pair_stats(q, common.jaccard)
    assert len(near) == 9
    assert analysis.late_minus_early(near) == pytest.approx(1.0)
    assert exact[-3:].all()


def test_classify():
    assert analysis.classify(-0.002, 0.004, 0.01) == "tie"
    assert analysis.classify(0.02, 0.05, 0.01) == "supported"
    assert analysis.classify(-0.05, -0.02, 0.01) == "opposite"
    assert analysis.classify(-0.02, 0.03, 0.01) == "inconclusive"


def test_bootstrap_is_seeded():
    v = np.arange(50) / 50
    assert analysis.bootstrap_ci(v, 1, 200) == analysis.bootstrap_ci(v, 1, 200)


def test_summarise_floor_forces_inconclusive():
    rows = [{"d": 1 / 3, "d_shuffled": 0.0, "early_near": 0, "late_near": 1, "early_exact": 0, "late_exact": 1}] * 10
    assert run_extension.summarise(rows)["verdict"] == "inconclusive"


def test_session_table_skips_wrong_length():
    df = pd.DataFrame({"session_id": ["s"] * 3, "query": ["a", "b", "c"]})
    assert run_extension.session_table(df, np.random.default_rng(0)) == []


def test_preflight_rejects_missing_or_broken_seal(tmp_path):
    assert run_extension.preflight(str(tmp_path), str(tmp_path / "x")) == ["no seal"]
    (tmp_path / "results").mkdir()
    (tmp_path / "p.md").write_text("a")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"p.md": "0" * 64}}))
    assert run_extension.preflight(str(tmp_path), str(tmp_path / "x")) == ["changed: p.md"]


def test_main_refuses_existing_run(tmp_path, monkeypatch):
    monkeypatch.setattr(common, "PKG", str(tmp_path))
    (tmp_path / "results" / "r").mkdir(parents=True)
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        run_extension.main("r")


def test_eval_cohort_excludes_dev_bucket():
    assert common.DEV_BUCKET not in run_extension.EVAL_BUCKETS
    assert len(run_extension.EVAL_BUCKETS) == 38
