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

See [S1](../s1-baselines/) for the accuracy route. The structure result is the more telling one, because preserving functional connectivity is what PGI was designed to do. One likely reason is that PGI decides which filters to keep but does not protect how the kept filters' outputs combine. Refitting the final layer then reshapes the output structure no matter which filters survived.

## Limits

- The criterion does not say how the best simple score is chosen for the structure route. We fixed the rule (highest mean accuracy at T1r) before any similarity was computed. Comparing against random filters instead gives the same conclusion.
- There are three networks, and the result is for a single architecture and dataset.

## What this means for the project

The proposal's claim that function-aware selection beats magnitude scores is not supported, and contribution C1 is dropped. The continual learning work goes ahead with pluggable scores, adaptive per-task capacity (C2) and the reproduction study (C3). Whether AFC itself stays central was decided separately by [S2](../s2-afc-beyond-logits/).
