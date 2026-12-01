<!-- Lab log for study `s2-afc-beyond-logits`. Newest entry first.
     Add an entry with `record.py log s2-afc-beyond-logits`; the format is in standards/RECORDS.md. -->

# 2026-12-01 — NO-GO: AFC adds 0.002 held-out R² beyond outputs and CKA
Study: s2-afc-beyond-logits · Author: Dewmina Wijekoon · Host: laptop · Commit: 3f1a545 · Runs: 20261129-2154-server-fidelity, 20261129-2156-server-fidelity

## Run
| What | Command or run id | Result |
|---|---|---|
| Measurement, first attempt | 20261129-2154-server-fidelity | exit 1: `AFCP_OUTPUTS` was not exported, so the S1 folder was not found; no rows written (outputs snapshot dropped at harvest) |
| Measurement | 20261129-2156-server-fidelity | 216 networks; every rebuild matched S1's T1r accuracy within 0.1 points |
| Harvest | `record.py harvest s2-afc-beyond-logits --from <server>:~/np_outputs` | 2 runs; fidelity.csv per network copied to `results/<tag>/` |
| Pre-registered analysis | `experiments/s2_analyse.py` (see the r0-go-no-go entry for the command) | `results/verdict.json`, `results/s2_folds.csv` |

## Findings
- Leave-one-network-out, base model (measured parameters removed, logit KL, CKA) against full model (+ AFC contrast similarity): R² 0.863 against 0.845, 0.813 against 0.826, and 0.900 against 0.910. The mean gain is +0.002, below the +0.05 pass mark.
- AFC's coefficient is positive in all three folds (+3.36, +1.26, +1.76), so the sign condition holds; the gain condition does not. Verdict NO-GO, as pre-registered.
- Exploratory, not part of the criterion: logit KL alone correlates with the T4 accuracy change at r = −0.94, CKA at 0.71 and AFC contrast similarity at 0.44. With only parameters removed as the base, adding AFC changes held-out R² by −0.009.
- The criterion's "budget" feature was implemented as the measured share of parameters removed, which differs from the nominal budget by at most 0.5 points.

## Next
- [ ] The team chooses the AFC framing (analysis lens; preservation objective; drift as a forgetting measure) and updates the plan and homepage chapter 3.

# 2026-11-29 — Measurement and analysis scripts written; rebuild reproduces S1 exactly
Study: s2-afc-beyond-logits · Author: Dewmina Wijekoon · Host: server · Commit: a1b2dcd · Runs: none (smoke test outside the records)

## Run
| What | Command or run id | Result |
|---|---|---|
| Analysis tests on synthetic data | `pytest tests/test_s2.py` | 3 passed (detects an informative feature, rejects a useless one, R0 structure route) |
| Smoke test on the server, one selector | `s2_fidelity.py --tag clean_s42 --selectors l1 --outputs ~/s2_smoke` | 6 networks measured in 1.2 min |

## Findings
- `experiments/s2_fidelity.py` rebuilds each S1 pruned network at T1r and measures AFC contrast similarity, logit KL and last-layer CKA on validation data. For the six L1 networks of clean_s42 the rebuilt T1r validation accuracy equals S1's to the hundredth (for example 67.12 at 75.8%), so S2 measures exactly the networks S1 evaluated.
- `experiments/s2_analyse.py` applies the approved criterion. One gap in R0's structure route was closed before any similarity was computed: the criterion does not say how the best simple score is chosen for that route, so we use the same rule as the accuracy route (highest mean accuracy change over the three networks), at T1r, where the similarity is measured.
- Only rebuild accuracies were looked at in the smoke test, not similarities.

## Next
- [ ] Commit the scripts, `git pull` AFC-Prune on the server, and run the measurement for clean_s42, clean_s43 and clean_s44 under `record.py run`.
- [ ] Run `s2_analyse.py` once the S1 gradient tiers (T4) finish for all three networks.
# 2026-11-29 — Success criterion approved before any measurement was made
Study: s2-afc-beyond-logits · Author: Dewmina Wijekoon · Host: laptop · Commit: a1b2dcd · Runs: none

## Run
| What | Command or run id | Result |
|---|---|---|
| Approve the success criterion in study.yaml | none | approved by the owner |

## Findings
- The criterion is pre-registered: no AFC, output-divergence or CKA measurement of S1's pruned networks exists yet.
- GO if adding AFC contrast similarity to a model of post-fine-tuning accuracy (budget, logit KL, CKA) raises leave-one-network-out R² by at least 0.05 on average, with the same coefficient sign in all three folds.

## Next
- [ ] Write the evaluation script (rebuild each pruned network at T1r, compute contrast_sim, logit_kl and linear_cka with afcprune.fidelity).
- [ ] Run it on the server; it is light enough to share the GPU with the S1 gradient run.
