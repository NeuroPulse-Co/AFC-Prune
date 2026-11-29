<!-- Lab log for study `s2-afc-beyond-logits`. Newest entry first.
     Add an entry with `record.py log s2-afc-beyond-logits`; the format is in standards/RECORDS.md. -->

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
