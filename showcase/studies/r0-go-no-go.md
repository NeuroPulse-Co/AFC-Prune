---
id: r0-go-no-go
repo: AFC-Prune
title: Does corrected PGI earn its place as the selection score for our continual learning methods?
workstream: W2
status: closed-negative
owner:
- Dewmina Wijekoon
started: '2026-11-29'
closed: '2026-12-01'
summary: Before we build our continual learning methods on corrected Principal Gradient Importance (PGI),
  we test it once more against the simple scores, with a pass mark we wrote down before seeing the gradient
  fine-tuning results. If PGI fails, it becomes one score among several, not the core of our method.
question: With fine-tuning after pruning, does corrected PGI keep at least as much accuracy as the best
  simple filter score, or preserve the network's functional connectivity measurably better?
hypothesis: 'We do not expect PGI to pass on accuracy: in S1''s closed-form tiers it lost to Taylor importance,
  batch-norm scale and weight size at every budget. It may still pass on functional connectivity, because
  preserving that structure is what PGI was designed for.'
success_criterion: 'Data: the S1 gradient fine-tuning results on the three clean networks (seeds 42, 43,
  44), on validation data, at 75.8% of parameters removed, for two recovery tiers: fine-tuning only the
  final layer with batch-norm statistics adapting (T1fc) and fine-tuning the whole network (T4). For each
  tier, the best simple score is the one among Taylor importance, batch-norm scale, L1, L2, FPGM, HRank
  and mean activation with the highest mean accuracy change over the three networks. For each network
  we take the paired difference d = PGI minus best simple score. GO on accuracy if, in both tiers, the
  mean of d is at least −1.0 point and no single d is below −2.0 points. GO on structure if, on the same
  networks and budget after the final layer is refitted (T1r), PGI''s output-layer contrast similarity
  to the unpruned network (afcprune.fidelity.compare, contrast_sim) is higher than the best simple score''s
  by at least 0.05 on average and on every network. GO overall if either holds; otherwise NO-GO, and PGI
  becomes one interchangeable score in W3 and W4. We chose paired per-network differences with a fixed
  margin because a 95% confidence interval from three seeds (about ±2.5 points) would let almost any score
  pass.'
criterion: pre_registered
verdict: NO-GO on both routes, so corrected PGI becomes one interchangeable score in our continual learning
  methods, not their core. On accuracy, PGI passes with the whole network fine-tuned (mean d −0.83, worst
  −1.72 against L1) but fails with only the final layer fine-tuned (mean d −1.97, worst −3.20 against
  batch-norm scale), and both tiers had to pass. On structure, PGI preserves the output layer's functional
  connectivity less well than Taylor importance on all three networks (mean d −0.084 against a required
  +0.05).
key_results:
- label: 'Accuracy route, final layer fine-tuned (T1fc): PGI minus batch-norm scale, 75.8% removed'
  value: -1.97
  unit: accuracy points (mean paired difference)
  split: val
  n_seeds: 3
  compare:
    label: pass mark
    value: -1.0
- label: 'Accuracy route, whole network fine-tuned (T4): PGI minus L1'
  value: -0.83
  unit: accuracy points (mean paired difference)
  split: val
  n_seeds: 3
  compare:
    label: pass mark
    value: -1.0
- label: 'Structure route (T1r): PGI minus Taylor importance, output-layer contrast similarity'
  value: -0.084
  unit: similarity (mean paired difference)
  split: val
  n_seeds: 3
  compare:
    label: pass mark
    value: 0.05
evidence:
- type: table
  title: PGI misses both pass marks
  caption: Each row compares corrected PGI with the best simple score on one network at 75.8% of parameters
    removed; negative means PGI did worse. To pass on accuracy, PGI had to stay within one point on average,
    and two on every network, in both fine-tuning tiers. It does so only when the whole network is fine-tuned.
    To pass on structure, PGI had to keep the output layer's functional connectivity at least 0.05 closer
    to the unpruned network than Taylor importance on every network; it is further away on all three.
  split: val
  columns:
  - key: route
    label: Test
  - key: network
    label: Network
  - key: best_simple
    label: Best simple score
  - key: d
    label: PGI minus best simple score
  labels:
    accuracy_T1fc: 'Accuracy, final layer fine-tuned (pass: mean ≥ −1.0, each ≥ −2.0)'
    accuracy_T4: 'Accuracy, whole network fine-tuned (pass: mean ≥ −1.0, each ≥ −2.0)'
    structure_T1r: 'Functional connectivity, final layer refitted (pass: each ≥ +0.05)'
    clean_s42: Network 1 (seed 42)
    clean_s43: Network 2 (seed 43)
    clean_s44: Network 3 (seed 44)
    bn_gamma: Batch-norm scale
    l1: Smallest weights (L1)
    taylor: Taylor importance
  rows:
  - route: accuracy_T1fc
    network: clean_s42
    best_simple: bn_gamma
    d: -1.22
  - route: accuracy_T1fc
    network: clean_s43
    best_simple: bn_gamma
    d: -3.2
  - route: accuracy_T1fc
    network: clean_s44
    best_simple: bn_gamma
    d: -1.5
  - route: accuracy_T4
    network: clean_s42
    best_simple: l1
    d: -1.14
  - route: accuracy_T4
    network: clean_s43
    best_simple: l1
    d: -1.72
  - route: accuracy_T4
    network: clean_s44
    best_simple: l1
    d: 0.38
  - route: structure_T1r
    network: clean_s42
    best_simple: taylor
    d: -0.091
  - route: structure_T1r
    network: clean_s43
    best_simple: taylor
    d: -0.026
  - route: structure_T1r
    network: clean_s44
    best_simple: taylor
    d: -0.136
  data: ../data/r0-go-no-go/evidence-01-pgi-misses-both-pass-marks.csv
  source_url: https://github.com/NeuroPulse-Co/AFC-Prune/blob/main/studies/r0-go-no-go/results/r0_paired.csv
code_url: https://github.com/NeuroPulse-Co/AFC-Prune/tree/main/studies/r0-go-no-go
---

<!-- Generated by record.py promote from studies/r0-go-no-go/study.yaml and FINDINGS.md. Edit those files, not this one. -->

## Verdict

NO-GO. Corrected Principal Gradient Importance (PGI) passes neither of the two routes we wrote down on 2026-11-29, before any gradient fine-tuning result had been read. It therefore becomes one interchangeable score in our continual learning methods, not their core.

## Evidence

All comparisons are at 75.8% of parameters removed, on validation data, on the three clean Conv2Net networks. Each one is a paired difference d = PGI minus the best simple score, computed per network.

| Route | Best simple score | d per network | Mean d | Pass mark | Result |
|---|---|---|---|---|---|
| Accuracy, final layer fine-tuned (T1fc) | batch-norm scale | −1.22, −3.20, −1.50 | −1.97 | mean ≥ −1.0, each ≥ −2.0 | fail |
| Accuracy, whole network fine-tuned (T4) | L1 | −1.14, −1.72, +0.38 | −0.83 | mean ≥ −1.0, each ≥ −2.0 | pass |
| Functional connectivity, final layer refitted (T1r) | Taylor importance | −0.091, −0.026, −0.136 | −0.084 | each ≥ +0.05 | fail |

The accuracy route needed both tiers to pass, and only the whole-network tier did. On the structure route, PGI's output-layer contrast similarity to the unpruned network averages 0.811. Taylor importance averages 0.895, and random filters 0.79 to 0.83. PGI does not preserve functional connectivity any better than chance.

The numbers come from `experiments/s2_analyse.py` (`r0_accuracy`, `r0_structure`) and are stored in `results/verdict.json` and `results/r0_paired.csv`.

## Why we think this happened

See [S1](https://github.com/NeuroPulse-Co/AFC-Prune/tree/main/studies/s1-baselines) for the accuracy route. The structure result is the more telling one, because preserving functional connectivity is what PGI was designed to do. One likely reason is that PGI decides which filters to keep but does not protect how the kept filters' outputs combine. Refitting the final layer then reshapes the output structure no matter which filters survived.

## Limits

- The criterion does not say how the best simple score is chosen for the structure route. We fixed the rule (highest mean accuracy at T1r) before any similarity was computed. Comparing against random filters instead gives the same conclusion.
- There are three networks, and the result is for a single architecture and dataset.

## What this means for the project

The proposal's claim that function-aware selection beats magnitude scores is not supported, and contribution C1 is dropped. The continual learning work goes ahead with pluggable scores, adaptive per-task capacity (C2) and the reproduction study (C3). Whether AFC itself stays central was decided separately by [S2](https://github.com/NeuroPulse-Co/AFC-Prune/tree/main/studies/s2-afc-beyond-logits).
