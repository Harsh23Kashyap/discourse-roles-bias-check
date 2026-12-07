import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import basil_features as bf  # noqa: E402
import run_extension as rx  # noqa: E402


def test_folds_cover_each_triple_once():
    flat = [t for fold in bf.FOLDS for t in fold]
    assert sorted(flat) == list(range(100))


def test_round_split_matches_paper_scheme():
    assert bf.round_split(0) == ([1, 2, 3, 4, 5, 6, 7, 8], 9)
    assert bf.round_split(9) == ([0, 1, 2, 3, 4, 5, 6, 7], 8)
    assert 9 not in bf.COHORT_ROUNDS and bf.DEV_SLICE_ROUND == 9


def test_prf_and_bootstrap_identity():
    y = np.array([1, 0, 1, 1, 0])
    assert bf.prf(y, np.array([1, 0, 0, 1, 1])) == (2 / 3, 2 / 3, 2 / 3)
    recs = [{"article": f"a{i}", "triple": i // 3, "y": [1, 0, 1], "pred": [1, 1, 0]} for i in range(9)]
    d, lo, hi, _ = bf.paired_bootstrap(recs, recs, n_boot=50)
    assert d == lo == hi == 0.0


def test_newsdiscourse_has_every_role():
    docs = bf.load_newsdiscourse("train")
    seen = {r for _, roles in docs for r in roles}
    assert seen == set(bf.ROLE_LABELS)


def test_guard_refuses_without_seal(tmp_path):
    assert rx.guard(str(tmp_path), str(tmp_path / "out")) == ["no seal: results/freeze.json is missing"]


def test_guard_refuses_changed_file_and_existing_output(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "f.txt").write_text("a")
    sys.path.insert(0, rx.TOOLKIT)
    from prt import integrity
    integrity.seal(str(tmp_path), ["f.txt"])
    (tmp_path / "out").mkdir()
    assert rx.guard(str(tmp_path), str(tmp_path / "out")) == [f"output exists, refusing to overwrite: {tmp_path / 'out'}"]
    (tmp_path / "f.txt").write_text("b")
    assert "changed: f.txt" in rx.guard(str(tmp_path), str(tmp_path / "new"))
