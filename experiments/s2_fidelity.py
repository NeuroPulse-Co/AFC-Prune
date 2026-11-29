"""
S2 – how similar is each S1 pruned network to its dense parent? (studies/s2-afc-beyond-logits)

  python experiments/s2_fidelity.py --dense PATH --tag NAME [--protocol clean] [--s1 DIR]

For one dense checkpoint, rebuilds every pruned network S1 evaluated, exactly as S1 did at tier T1r
(same scores, the kept counts from S1's alloc.json, prune, closed-form ridge head), and measures on val:
  contrast_sim, embed_sim, pg1_cos, K_dist   output-layer AFC structure vs the dense network
                                             (fidelity.compare; groups and σ fixed by the dense network)
  logit_kl                                   mean KL(dense ‖ pruned) of the output distribution
  cka_last                                   linear CKA of the last conv layer's pooled activations
It also recomputes the T1r validation accuracy and stores S1's value next to it, so a rebuild that does not
reproduce S1 is visible (rebuild_ok). Nothing is trained; the run is light on the GPU.

Output <outputs>/s2/<tag>/fidelity.csv (one row per selector × budget; finished rows are skipped on restart).
"""

import argparse
import csv
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

from afcprune import allocate, config as C, data, fidelity, models, pipeline, protocol  # noqa: E402
from afcprune import recovery, surgery  # noqa: E402
from afcprune.scores import ScoreContext, get  # noqa: E402
from s1_baselines import Limited, selector_list, val_metrics  # noqa: E402

FIELDS = ["tag", "selector", "budget", "kept", "params_red", "t1r_val_acc", "s1_t1r_val_acc", "rebuild_ok",
          "contrast_sim", "embed_sim", "pg1_cos", "K_dist", "logit_kl", "cka_last", "minutes"]


def parse():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dense", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--model", default="conv2net", choices=list(models.MODELS))
    ap.add_argument("--protocol", default="clean", choices=["clean"])
    ap.add_argument("--outputs", default=str(C.OUTPUTS_DIR))
    ap.add_argument("--s1", default=None, help="S1 output folder for this tag (default <outputs>/s1/<tag>)")
    ap.add_argument("--selectors", default="pgi_aligned,pgi_literal,l1,l2,random,bn_gamma,fpgm,taylor,hrank,act_mean")
    ap.add_argument("--random-seeds", default="0,1,2")
    ap.add_argument("--ft-seed", type=int, default=C.SEED)
    ap.add_argument("--calib-batches", type=int, default=20)
    ap.add_argument("--tol", type=float, default=0.1, help="max |t1r_val_acc − S1's| for rebuild_ok (points)")
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--backend", default=C.AUGMENT_BACKEND, choices=["gpu", "torchvision"])
    return ap.parse_args()


def s1_rows(path):
    with open(path) as f:
        return {(r["selector"], r["budget"]): r for r in csv.DictReader(f) if r["tier"] == "T1r"}


def done_keys(path):
    if not path.exists():
        return set()
    with open(path) as f:
        return {(r["selector"], r["budget"]) for r in csv.DictReader(f)}


def append(path, row):
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)


def main():
    args = parse()
    torch.manual_seed(args.ft_seed); np.random.seed(args.ft_seed)
    device = torch.device(args.device)
    s1 = Path(args.s1) if args.s1 else Path(args.outputs) / "s1" / args.tag
    alloc = __import__("json").loads((s1 / "alloc.json").read_text())
    ref_rows = s1_rows(s1 / "results.csv")
    out = Path(args.outputs) / "s2" / args.tag
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "fidelity.csv"
    done = done_keys(csv_path)
    t_start = time.time()

    splits = protocol.get_splits(args.protocol)
    L = lambda s, bs, aug, seed=args.ft_seed: data.loader(s, bs, aug, device, args.backend, seed)  # noqa
    val = L(splits.val, 1000, False)
    train_plain = L(splits.train, 500, False)
    calib = Limited(L(splits.train, 250, False), args.calib_batches)

    dense = models.build(args.model).to(device)
    dense.load_state_dict(torch.load(args.dense, map_location=device, weights_only=True))
    dense.eval()
    last = dense.CONV_SEQ[-1][0]
    layers = ("out", last)

    # Same PCA components as S1 (PGI needs them), from the same pg split and bootstrap settings.
    con = pipeline.output_contrast(dense, L(splits.pg, 500, False), n_boot=30)

    # Reference structure on val: groups by the dense network's correctness, σ fixed by the dense network.
    ref_acts, labels, preds = fidelity.collect(dense, val, layers)
    idx = fidelity.groups(labels, preds == labels)
    ref = fidelity.structure(ref_acts["out"], idx)
    print(f"[{args.tag}] dense val structure: σ {ref['sigma']:.3f}  groups {len(idx)}", flush=True)

    for label, base, seed in selector_list(args):
        ctx = ScoreContext(device=device, calib=calib, seed=seed,
                           extra={"components": con["comps"], "hrank_batches": 5})
        scores = get(base)(dense, ctx)
        for key in [k for k in alloc if k.startswith(f"{label}|")]:
            b = key.split("|", 1)[1]
            if (label, b) in done or (label, b) not in ref_rows:
                continue
            t1 = time.time()
            kept = alloc[key]["kept"]
            pm = surgery.prune(dense, allocate.keep_from_counts(scores, kept))
            recovery.ridge_head(pm, train_plain, val, C.RIDGE_LAMBDAS, target="logits", teacher=dense)
            pm.eval()
            acc = val_metrics(pm, val)[0]
            acts, _, _ = fidelity.collect(pm, val, layers)
            other = fidelity.structure(acts["out"], idx, sigma=ref["sigma"], units=ref["units"])
            cmp = fidelity.compare(ref, other)
            s1_acc = float(ref_rows[(label, b)]["val_acc"])
            row = dict(tag=args.tag, selector=label, budget=b, kept="/".join(str(kept[c]) for c in kept),
                       params_red=ref_rows[(label, b)]["params_red"], t1r_val_acc=round(acc, 2),
                       s1_t1r_val_acc=s1_acc, rebuild_ok=abs(acc - s1_acc) <= args.tol,
                       contrast_sim=round(cmp["contrast_sim"], 6), embed_sim=round(cmp["embed_sim"], 6),
                       pg1_cos=round(cmp["pg1_cos"], 6), K_dist=round(cmp["K_dist"], 6),
                       logit_kl=round(fidelity.logit_kl(ref_acts["out"], acts["out"]), 6),
                       cka_last=round(fidelity.linear_cka(ref_acts[last], acts[last]), 6),
                       minutes=round((time.time() - t1) / 60, 2))
            append(csv_path, row)
            print(f"  {label:12s} {b:>5}  rebuild {'ok ' if row['rebuild_ok'] else 'OFF'}  measured "
                  f"({row['minutes']} min)", flush=True)
    print(f"\n[{args.tag}] done in {(time.time() - t_start) / 60:.1f} min")


if __name__ == "__main__":
    main()
