"""S2 analysis on synthetic data: the leave-one-network-out test and R0's structure route."""
import csv
import importlib.util
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("s2a", Path(__file__).resolve().parent.parent / "experiments" / "s2_analyse.py")
s2a = importlib.util.module_from_spec(spec); spec.loader.exec_module(s2a)


def _recs(extra_weight, seed=0):
    rng = np.random.default_rng(seed)
    recs = []
    for t in ("a", "b", "c"):
        for i in range(60):
            pr, kl, cka, cs = rng.uniform(50, 90), rng.uniform(0, 1), rng.uniform(0.5, 1), rng.uniform(0, 1)
            y = -0.2 * pr - 2 * kl + 3 * cka + extra_weight * cs + rng.normal(0, 0.3)
            recs.append(dict(tag=t, params_red=pr, logit_kl=kl, cka=cka, contrast_sim=cs, y=y))
    return recs


def test_lono_detects_an_informative_feature():
    res = s2a.lono(_recs(extra_weight=5.0))
    assert res["go"] and res["mean_r2_gain"] > 0.05 and len(res["folds"]) == 3


def test_lono_rejects_a_useless_feature():
    res = s2a.lono(_recs(extra_weight=0.0))
    assert not res["go"] and abs(res["mean_r2_gain"]) < 0.05


def test_r0_structure_route(tmp_path):
    tags = ["a", "b", "c"]
    for t in tags:
        (tmp_path / t).mkdir()
        with open(tmp_path / t / "results.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["selector", "budget", "tier", "d_acc"])
            w.writeheader()
            for s, acc in [("taylor", -8.0), ("l1", -9.0), ("pgi_aligned", -10.0)]:
                w.writerow(dict(selector=s, budget="75.8", tier="T1r", d_acc=acc))
    recs = [dict(tag=t, selector=s, budget="75.8", contrast_sim=v)
            for t in tags for s, v in [("taylor", 0.80), ("l1", 0.95), ("pgi_aligned", 0.90)]]
    res = s2a.r0_structure(recs, tmp_path, tags)
    assert res["best_simple"] == "taylor"           # best by accuracy, not by similarity
    assert abs(res["mean_d"] - 0.10) < 1e-9 and res["go"]
