## Verdict

NO-GO. Across 216 pruned networks, the similarity of output-layer Artificial Functional Connectivity (AFC) to the unpruned network does not predict accuracy after fine-tuning any better than measures computed directly from the outputs. Adding it raises the held-out R² by 0.002, and we required 0.05. AFC therefore becomes a way to describe and compare networks, not the core of our method.

## Evidence

- **Data.** We used every S1 pruned network on the three clean networks: 12 selection methods × 6 budgets × 3 networks, each with the final layer refitted (T1r). For each one we rebuilt the network and checked that its validation accuracy matched S1's. All 216 matched to within 0.1 points. We then measured three similarities to its unpruned parent on validation data: AFC contrast similarity, mean output divergence (logit KL) and linear CKA of the last convolutional layer. The target is S1's accuracy change after fine-tuning the whole network (T4).
- **Leave-one-network-out.** Each fold fits on two networks and tests on the third.

| Held-out network | R² without AFC | R² with AFC | AFC coefficient |
|---|---|---|---|
| seed 42 | 0.863 | 0.845 | +3.36 |
| seed 43 | 0.813 | 0.826 | +1.26 |
| seed 44 | 0.900 | 0.910 | +1.76 |
| **Mean** | **0.858** | **0.860** | same sign in all folds |

The gain is +0.002 against a pass mark of +0.05. The coefficient keeps its sign, so the second condition holds, but the gain condition fails.

- **Exploratory, not part of the criterion.** Logit KL alone correlates with the target at r = −0.94, and AFC contrast similarity at r = 0.44. Even using only the budget and AFC, AFC adds nothing: −0.009 R².

The numbers come from `experiments/s2_analyse.py` and are stored in `results/verdict.json` and `results/s2_folds.csv`. The per-network measurements are in `results/<network>/fidelity.csv`.

## Why we think this happened

Our AFC contrast is computed from the same output activations that logit KL compares, grouped by whether the dense network was right or wrong. Whatever the AFC structure captures about a pruned network, the output distributions already show, and more directly. The pre-registered hypothesis allowed for exactly this.

## Limits

- The criterion names "budget" as a feature. We used the measured share of parameters removed, which differs from the nominal budget by at most half a point (for example 49.74% for "50%").
- Only output-layer AFC was tested. AFC of hidden layers might behave differently, but that would be a new question with its own pre-registration.
- One small architecture, and the target is post-fine-tuning accuracy within a single task. AFC drift during continual learning is untested.

## What this means for the project

Together with [R0](../r0-go-no-go/), this closes the question of whether AFC should steer pruning. AFC will not be the selection score or the main objective. It stays in the project as an analysis lens, for describing how tasks share and change a network. The method rests on adaptive per-task capacity (C2) and pluggable scores, and the reproduction study (C3) becomes a thesis chapter. The AFC framing for W3 and W4 is the team's decision, recorded in the project plan.
