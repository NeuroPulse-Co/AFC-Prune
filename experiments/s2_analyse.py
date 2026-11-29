"""
S2 analysis – the pre-registered test in studies/s2-afc-beyond-logits/study.yaml, plus R0's structure route.

  python experiments/s2_analyse.py --s1 DIR --s2 DIR [--tags clean_s42,clean_s43,clean_s44] [--out verdict.json]

--s1 holds <tag>/results.csv from S1 (needs the T4 rows); --s2 holds <tag>/fidelity.csv from s2_fidelity.py.

S2 (as approved 2026-11-29): target = accuracy change after full fine-tuning (T4) from S1. Base model:
target ~ params removed + logit KL + CKA. Full model: base + AFC contrast similarity. Leave-one-network-out:
fit on two networks, predict the third. GO if the full model's held-out R² beats the base model's by at least
0.05 on average over the three folds AND the contrast-similarity coefficient has the same sign in every fold.

R0 structure route (studies/r0-go-no-go): at 75.8% removed (T1r), PGI's contrast similarity minus the best
simple score's must be ≥ 0.05 on average and on every network. The criterion does not say how "best" is chosen
for this route; we choose it as in the accuracy route (highest mean accuracy change over the three networks),
at T1r, the tier the similarity is measured at. This choice was fixed before any similarity was computed.
"""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

SIMPLE = ["taylor", "bn_gamma", "l1", "l2", "fpgm", "hrank", "act_mean"]
S2_MARGIN = 0.05
R0_MARGIN = 0.05
R0_BUDGET = "75.8"


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def table(s1_dir, s2_dir, tags):
    """One record per (tag, selector, budget) with the S2 features and S1's T4 accuracy change."""
    recs = []
    for t in tags:
        t4 = {(r["selector"], r["budget"]): float(r["d_acc"])
              for r in read(Path(s1_dir) / t / "results.csv") if r["tier"] == "T4"}
        for r in read(Path(s2_dir) / t / "fidelity.csv"):
            k = (r["selector"], r["budget"])
            if k not in t4:
                continue
            recs.append(dict(tag=t, selector=r["selector"], budget=r["budget"],
                             params_red=float(r["params_red"]), logit_kl=float(r["logit_kl"]),
                             cka=float(r["cka_last"]), contrast_sim=float(r["contrast_sim"]),
                             rebuild_ok=r["rebuild_ok"] == "True", y=t4[k]))
    return recs


def _fit(X, y):
    X1 = np.column_stack([np.ones(len(X)), X])
    beta, *_ = np.linalg.lstsq(X1, y, rcond=None)
    return beta


def _r2(y, yhat):
    ss = ((y - y.mean()) ** 2).sum()
    return 1.0 - ((y - yhat) ** 2).sum() / ss if ss > 0 else float("nan")


def lono(recs, base=("params_red", "logit_kl", "cka"), extra="contrast_sim"):
    """Leave-one-network-out: per held-out tag, held-out R² of base and base+extra, and extra's coefficient."""
    tags = sorted({r["tag"] for r in recs})
    folds = []
    for held in tags:
        tr = [r for r in recs if r["tag"] != held]
        te = [r for r in recs if r["tag"] == held]
        ytr, yte = np.array([r["y"] for r in tr]), np.array([r["y"] for r in te])
        res = dict(held_out=held, n_train=len(tr), n_test=len(te))
        for name, feats in (("base", list(base)), ("full", list(base) + [extra])):
            Xtr = np.array([[r[f] for f in feats] for r in tr])
            Xte = np.array([[r[f] for f in feats] for r in te])
            beta = _fit(Xtr, ytr)
            res[f"r2_{name}"] = float(_r2(yte, np.column_stack([np.ones(len(Xte)), Xte]) @ beta))
            if name == "full":
                res["coef_extra"] = float(beta[-1])
        folds.append(res)
    gain = float(np.mean([f["r2_full"] - f["r2_base"] for f in folds]))
    signs = {np.sign(f["coef_extra"]) for f in folds}
    return dict(folds=folds, mean_r2_gain=gain, same_sign=len(signs) == 1 and 0 not in signs,
                go=gain >= S2_MARGIN and len(signs) == 1 and 0 not in signs)


def r0_structure(recs_all, s1_dir, tags):
    """R0 structure route from the T1r-measured contrast similarities."""
    t1r = {}
    for t in tags:
        for r in read(Path(s1_dir) / t / "results.csv"):
            if r["tier"] == "T1r" and r["budget"] == R0_BUDGET:
                t1r[(t, r["selector"])] = float(r["d_acc"])
    mean_acc = {s: np.mean([t1r[(t, s)] for t in tags]) for s in SIMPLE if all((t, s) in t1r for t in tags)}
    best = max(mean_acc, key=mean_acc.get)
    cs = {(r["tag"], r["selector"]): r["contrast_sim"] for r in recs_all if r["budget"] == R0_BUDGET}
    d = [cs[(t, "pgi_aligned")] - cs[(t, best)] for t in tags]
    return dict(best_simple=best, d_per_network=dict(zip(tags, d)), mean_d=float(np.mean(d)),
                go=float(np.mean(d)) >= R0_MARGIN and min(d) >= R0_MARGIN)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--s1", required=True)
    ap.add_argument("--s2", required=True)
    ap.add_argument("--tags", default="clean_s42,clean_s43,clean_s44")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    tags = a.tags.split(",")
    recs = table(a.s1, a.s2, tags)
    bad = [r for r in recs if not r["rebuild_ok"]]
    verdict = dict(n=len(recs), rebuild_failures=len(bad), s2=lono(recs), r0_structure=r0_structure(recs, a.s1, tags))
    text = json.dumps(verdict, indent=1)
    print(text)
    if a.out:
        Path(a.out).write_text(text + "\n")


if __name__ == "__main__":
    main()
