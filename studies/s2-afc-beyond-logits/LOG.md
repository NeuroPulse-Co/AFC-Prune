<!-- Lab log for study `s2-afc-beyond-logits`. Newest entry first.
     Add an entry with `record.py log s2-afc-beyond-logits`; the format is in standards/RECORDS.md. -->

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
